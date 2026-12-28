"""Validate a Sap release tag and update the two versioned fields in its formula."""
from pathlib import Path
import re
import sys

from package import field


VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
DOWNLOAD = "https://github.com/rtzll/sap/releases/download"


def version(tag):
    if not re.fullmatch("v" + VERSION, tag):
        raise ValueError("Expected a stable version tag like v0.2.3")
    return tuple(map(int, tag[1:].split(".")))


def notes(tag, current, changelog):
    version(tag)
    if tag != "v" + current:
        raise ValueError("Tag does not match package.blood")
    sections = re.split(r"^## (.+)$", changelog, flags=re.MULTILINE)
    entries = [body.strip() for title, body in zip(sections[1::2], sections[2::2]) if title == current]
    if len(entries) != 1 or not entries[0]:
        raise ValueError("Expected one nonempty changelog entry for " + current)
    return entries[0]


def formula(text, tag, digest):
    target = version(tag)
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid archive checksum")
    pattern = (
        rf'^  url "{re.escape(DOWNLOAD)}/v({VERSION})/git-sap-\1-macos-arm64\.tar\.gz"\n'
        r'  sha256 "([0-9a-f]{64})"$'
    )
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1 or len(re.findall(r"^  (?:url|sha256) ", text, re.MULTILINE)) != 2:
        raise ValueError("Unexpected git-sap.rb format")
    match = matches[0]
    old = version("v" + match[1])
    if target < old or (target == old and digest != match[2]):
        raise ValueError("Refusing to downgrade Sap or replace a published checksum")
    url = f"{DOWNLOAD}/{tag}/git-sap-{tag[1:]}-macos-arm64.tar.gz"
    return text[:match.start()] + f'  url "{url}"\n  sha256 "{digest}"' + text[match.end():]


if __name__ == "__main__":
    command, tag, *args = sys.argv[1:]
    entry = notes(tag, field("version"), Path("CHANGELOG.md").read_text())
    if command == "notes":
        print(entry)
    elif command == "formula":
        digest, filename = args
        path = Path(filename)
        if path.is_symlink() or path.name != "git-sap.rb":
            raise SystemExit("Expected a regular git-sap.rb")
        path.write_text(formula(path.read_text(), tag, digest))
    else:
        raise SystemExit("Expected notes or formula")
