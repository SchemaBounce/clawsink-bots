#!/usr/bin/env python3
"""Unit tests for check-content.py."""

import importlib.util
import pathlib
import shutil
import subprocess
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

    def test_ref_after_another_key_fails(self):
        text = 'plugins:\n  - slot: "oauth"\n    ref: "composio@latest"\n'
        self.assertEqual(len(errors_for("bots/a/BOT.md", text)), 1)

    def test_exact_refs_pass(self):
        text = 'plugins:\n  - ref: "@openclaw/msteams@2026.12.18"\n    slot: "channel"\nskills:\n  - ref: "skills/x"\n'
        self.assertEqual(errors_for("templates/a/TEMPLATE.md", text), [])


class Wording(unittest.TestCase):
    def test_only_surface_fails(self):
        self.assertEqual(len(errors_for("bots/a/SOUL.md", "The Inbox is the ONLY approval surface.\n")), 1)

    def test_competitor_names_fail_in_data_kits(self):
        self.assertEqual(len(errors_for("data-kits/a/sample-data.json", '{"id": "fivetran-promo"}\n')), 1)

    def test_skills_are_checked(self):
        self.assertEqual(len(errors_for("skills/a/SKILL.md", "There is no other approval channel.\n")), 1)

    def test_word_containing_a_name_passes(self):
        self.assertEqual(errors_for("bots/a/SOUL.md", "Ask Shevon about the estuarys.\n"), [])


class ModelIds(unittest.TestCase):
    """Runs tests/bots/validate-manifest.sh against a throwaway repository."""

    def run_validator(self, model):
        source = pathlib.Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            for relative in ("tests/bots/validate-manifest.sh", "catalog/llm-catalog-snapshot.json"):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(source / relative, root / relative)
            (root / "bots/a").mkdir(parents=True)
            (root / "bots/a/BOT.md").write_text(
                "---\napiVersion: v1\nkind: Bot\nmetadata:\n  name: a\n  version: \"1.0.0\"\n"
                f"  description: d\n  category: c\nmodel:\n  provider: anthropic\n  preferred: {model}\n---\n",
                encoding="utf-8",
            )
            return subprocess.run(
                ["bash", str(root / "tests/bots/validate-manifest.sh")], capture_output=True, text=True, check=False
            )

    def test_pinned_id_fails(self):
        result = self.run_validator("claude-haiku-4-5-20251001")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("not a pinned model id", result.stdout)

    def test_known_and_unknown_aliases_pass(self):
        self.assertEqual(self.run_validator("haiku_latest").returncode, 0)
        unknown = self.run_validator("brand_new_latest")
        self.assertEqual(unknown.returncode, 0, unknown.stdout)
        self.assertIn("not in the catalog snapshot", unknown.stdout)


if __name__ == "__main__":
    unittest.main()
