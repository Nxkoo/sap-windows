"""Exercise the release checks without credentials, network access or a public tag."""
from pathlib import Path
import unittest

from package import field
from release import formula, notes


OLD = "a" * 64
NEW = "b" * 64
FORMULA = f'''class GitSap < Formula
  url "https://github.com/rtzll/sap/releases/download/v0.2.9/git-sap-0.2.9-macos-arm64.tar.gz"
  sha256 "{OLD}"
  license "MIT"
end
'''


class ReleaseTests(unittest.TestCase):
    def test_current_package_has_release_notes(self):
        current = field("version")
        entry = notes("v" + current, current, Path("CHANGELOG.md").read_text())
        self.assertTrue(entry)
        self.assertNotIn("\n## ", entry)

    def test_notes_only_for_matching_stable_tag(self):
        text = "## 0.3.0\n\n- Changes\n\n## 0.2.9\n\n- Earlier\n"
        self.assertEqual(notes("v0.3.0", "0.3.0", text), "- Changes")
        for tag in ["v0.2.9", "0.3.0", "v0.03.0", "v0.3.0-rc", "v0.3.0\n", "v0.3.x"]:
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                notes(tag, "0.3.0", text)
        for bad in ["", "## 0.3.0\n\n## 0.2.9\n- Old\n", text + text]:
            with self.assertRaises(ValueError):
                notes("v0.3.0", "0.3.0", bad)

    def test_numeric_upgrade_and_retry(self):
        updated = formula(FORMULA, "v0.2.10", NEW)
        self.assertEqual(updated, FORMULA.replace("0.2.9", "0.2.10").replace(OLD, NEW))
        self.assertEqual(formula(updated, "v0.2.10", NEW), updated)

    def test_no_downgrades_or_replacements(self):
        for tag in ["v0.2.8", "v0.2.9", "v0.1.10"]:
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                formula(FORMULA, tag, NEW)

    def test_unexpected_digest_or_formula(self):
        for invalid in ["", NEW[:-1], "z" * 64, NEW + "\n"]:
            with self.assertRaises(ValueError):
                formula(FORMULA, "v0.3.0", invalid)
        for changed in [FORMULA * 2, FORMULA.replace("v0.2.9", "v0.2.8"),
                        FORMULA.replace("rtzll/sap", "other/tool"), FORMULA.replace(OLD, "")]:
            with self.assertRaises(ValueError):
                formula(changed, "v0.3.0", NEW)


if __name__ == "__main__":
    unittest.main()
