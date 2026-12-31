import json
import os
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEN = os.path.join(REPO, "scripts", "generate-manifest-index.py")


class ManifestIndex(unittest.TestCase):
    def test_index_is_current(self):
        r = subprocess.run([sys.executable, GEN, "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_index_covers_every_manifest(self):
        with open(os.path.join(REPO, "index.json"), encoding="utf-8") as fh:
            idx = json.load(fh)
        for section, directory, filename in [
            ("bots", "bots", "BOT.md"), ("domainTemplates", "templates", "TEMPLATE.md"),
            ("packs", "packs", "PACK.md"), ("tools", "tools", "SERVER.md"),
            ("rules", "rules", "RULE.md"), ("dataKits", "data-kits", "KIT.md"),
        ]:
            expected = sorted(d for d in os.listdir(os.path.join(REPO, directory))
                              if os.path.isfile(os.path.join(REPO, directory, d, filename)))
            self.assertTrue(expected, section)
            self.assertEqual(sorted(idx[section]), expected, section)

    def test_check_fails_when_index_is_missing_or_changed(self):
        path = os.path.join(REPO, "index.json")
        with open(path, encoding="utf-8") as fh:
            original = fh.read()
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(original.replace('"schemaVersion": 1', '"schemaVersion": 2', 1))
            r = subprocess.run([sys.executable, GEN, "--check"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            os.remove(path)
            r = subprocess.run([sys.executable, GEN, "--check"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
        finally:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(original)

    def test_entries_are_mappings(self):
        with open(os.path.join(REPO, "index.json"), encoding="utf-8") as fh:
            idx = json.load(fh)
        self.assertEqual(idx["schemaVersion"], 1)
        for section in ("bots", "domainTemplates", "packs", "tools", "rules", "dataKits"):
            for name, entry in idx[section].items():
                self.assertIsInstance(entry, dict, f"{section}/{name}")


if __name__ == "__main__":
    unittest.main()
