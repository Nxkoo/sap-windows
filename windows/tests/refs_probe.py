"""python refs_probe.py PATH_TO_GIT_SAP_EXE EXISTING_SCRATCH_DIRECTORY

Only for synthetic fixtures. Never disable Git filters on real repositories.
Use a quiet dedicated volume. Free-byte deltas include metadata and unrelated
writes. Compare fsutil LCN ranges before/after editing, not just file sizes.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

exe, base = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "SAP_"))}
env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, SAP_TRACE="1")


def run(path, *args):
    result = subprocess.run(args, cwd=path, env=env, capture_output=True)
    if result.returncode:
        raise RuntimeError((args, result.stderr, result.stdout))
    return result


def extents(path):
    # Flush delayed allocations before asking ReFS for physical mappings.
    with path.open("r+b") as stream:
        os.fsync(stream.fileno())
    result = subprocess.run(["fsutil", "file", "queryextents", path],
                            capture_output=True)
    print(path.name, (result.stdout + result.stderr).decode(errors="replace")[:1200])
    if result.returncode:
        print("Extents unavailable. Physical sharing unverified.")


with tempfile.TemporaryDirectory(prefix="sap-ab-", dir=base) as scratch:
    root = Path(scratch)
    seed = root / "seed"
    repo = root / "source"
    run(root, "git", "init", "-b", "main", seed)
    data = os.urandom(8 * 1024 * 1024)
    (seed / "sample.bin").write_bytes(data)
    run(seed, "git", "add", "sample.bin")
    run(seed, "git", "-c", "user.name=Probe", "-c", "user.email=test@example.invalid",
        "commit", "-m", "fixture")
    run(root, "git", "clone", "--no-local", seed, repo)
    print(run(repo, exe, "doctor").stdout.decode())
    for i, mode in enumerate(("git", "sap", "sap", "git")):
        branch = f"trial{i}"
        dest = root / branch
        command = (exe, "new") if mode == "sap" else ("git", "worktree", "add")
        before = shutil.disk_usage(root).free
        start = time.perf_counter()
        result = run(repo, *command, "-b", branch, dest)
        status = run(dest, "git", "status", "--porcelain")
        elapsed = time.perf_counter() - start
        with (dest / "sample.bin").open("r+b") as stream:
            os.fsync(stream.fileno())
        time.sleep(0.25)
        print(mode, round(elapsed, 3), "s, volume bytes used",
              before - shutil.disk_usage(root).free, result.stderr.decode(errors="replace"))
        source = repo / "sample.bin"
        copy = dest / source.name
        if status.stdout or copy.samefile(source) or copy.read_bytes() != data:
            raise RuntimeError("Invalid checkout or hardlink")
        if mode == "sap" and b"copied tracked files" in result.stderr:
            print("source, copy before edit")
            extents(source)
            extents(copy)
        with copy.open("r+b") as stream:
            stream.write(bytes([data[0] ^ 255]))
            stream.flush()
            os.fsync(stream.fileno())
        if source.read_bytes() != data or copy.read_bytes()[0] == data[0]:
            raise RuntimeError("Edit isolation failed")
        if mode == "sap" and b"copied tracked files" in result.stderr:
            print("copy after edit")
            extents(copy)
        run(dest, "git", "restore", "--", "sample.bin")
        run(repo, "git", "worktree", "remove", dest)
print("Clean checkouts, independent edits and cleanup passed.")
