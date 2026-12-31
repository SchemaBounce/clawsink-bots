#!/usr/bin/env python3
"""Tests for check-manifest-versions.py."""
import importlib.util
import pathlib
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    "check_manifest_versions", pathlib.Path(__file__).with_name("check-manifest-versions.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def manifest(version, extra=""):
    return f'---\nmetadata:\n  name: demo\n  version: "{version}"\n{extra}---\n'


class ManifestVersionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.server = self.root / "tools" / "demo"
        self.server.mkdir(parents=True)

    def write(self, version, changelog=None, extra=""):
        (self.server / "SERVER.md").write_text(manifest(version, extra))
        if changelog:
            (self.server / "CHANGELOG.md").write_text(f"# demo\n\n## {changelog}\n")

    def commit(self):
        for args in (["init", "-q"], ["add", "-A"],
                     ["-c", "user.name=t", "-c", "user.email=t@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "base"]):
            subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def test_first_version_needs_no_changelog(self):
        self.write("1.0.0")
        self.assertEqual(checker.check(self.root), [])

    def test_later_version_needs_a_changelog(self):
        self.write("1.0.1")
        self.assertIn("needs a CHANGELOG.md", checker.check(self.root)[0])

    def test_changelog_heading_must_match(self):
        self.write("1.0.2", changelog="1.0.1")
        self.assertIn("## 1.0.2", checker.check(self.root)[0])

    def test_changed_manifest_needs_a_higher_version(self):
        self.write("1.0.0")
        self.commit()
        self.write("1.0.0", extra="transport: {}\n")
        self.assertIn("above 1.0.0", checker.check(self.root, "HEAD")[0])
        self.write("1.0.1", changelog="1.0.1", extra="transport: {}\n")
        self.assertEqual(checker.check(self.root, "HEAD"), [])

    def test_unchanged_server_passes_against_base(self):
        self.write("1.0.0")
        self.commit()
        self.assertEqual(checker.check(self.root, "HEAD"), [])

    def test_new_server_passes_against_base(self):
        (self.root / "README").write_text("x\n")
        self.commit()
        self.write("1.0.0")
        self.assertEqual(checker.check(self.root, "HEAD"), [])

    def test_unknown_base_ref_fails_loudly(self):
        self.write("1.0.0")
        self.commit()
        with self.assertRaises(subprocess.CalledProcessError):
            checker.check(self.root, "no-such-ref")


if __name__ == "__main__":
    unittest.main()
