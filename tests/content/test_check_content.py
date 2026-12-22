#!/usr/bin/env python3
"""Unit tests for check-content.py."""

import importlib.util
import pathlib
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("check_content", pathlib.Path(__file__).with_name("check-content.py"))
check_content = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_content)


def errors_for(relative, text):
    with tempfile.TemporaryDirectory() as directory:
        path = pathlib.Path(directory, relative)
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        return check_content.check(pathlib.Path(directory))


class PluginRefs(unittest.TestCase):
    def test_floating_refs_fail(self):
        for ref in ("composio@latest", "memory-lancedb@^2.0.0", "x@~1.2.0", "x@2", "gog", "@openclaw/msteams"):
            with self.subTest(ref=ref):
                self.assertEqual(len(errors_for("bots/a/BOT.md", f'plugins:\n  - ref: "{ref}"\n')), 1)

    def test_exact_refs_pass(self):
        text = 'plugins:\n  - ref: "@openclaw/msteams@2026.12.18"\n    slot: "channel"\nskills:\n  - ref: "skills/x"\n'
        self.assertEqual(errors_for("templates/a/TEMPLATE.md", text), [])


class Wording(unittest.TestCase):
    def test_only_surface_fails(self):
        self.assertEqual(len(errors_for("bots/a/SOUL.md", "The Inbox is the ONLY approval surface.\n")), 1)

    def test_competitor_names_fail_in_data_kits(self):
        self.assertEqual(len(errors_for("data-kits/a/sample-data.json", '{"id": "fivetran-promo"}\n')), 1)

    def test_word_containing_a_name_passes(self):
        self.assertEqual(errors_for("bots/a/SOUL.md", "Ask Shevon about the estuarys.\n"), [])


if __name__ == "__main__":
    unittest.main()
