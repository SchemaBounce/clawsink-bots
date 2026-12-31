#!/usr/bin/env python3
"""The rule validator fails on an enforce block that cannot take effect."""

import pathlib
import subprocess
import tempfile
import unittest

VALIDATOR = pathlib.Path(__file__).with_name("validate-manifest.sh")


def validate(applies_to, pattern, name="github-safety"):
    with tempfile.TemporaryDirectory() as tmp:
        rule = pathlib.Path(tmp, name)
        rule.mkdir()
        rule.joinpath("prompt.md").write_text("## Rule\n")
        rule.joinpath("RULE.md").write_text(
            "---\nkind: Rule\nmetadata:\n"
            f"  name: {name}\n  displayName: R\n  version: '1.0.0'\n  description: d\n"
            f"severity: hard\nappliesTo: [{applies_to}]\n"
            f'enforce:\n  askTools: ["{pattern}"]\n---\n'
        )
        return subprocess.run(["bash", str(VALIDATOR), tmp], capture_output=True, text=True)


class EnforceTargets(unittest.TestCase):
    def test_pattern_matching_a_listed_tool_passes(self):
        for server in ("github", "github-official", "github-remote"):
            result = validate(f"tools/{server}", "*__merge_pull_request")
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_pattern_matching_no_tool_fails(self):
        result = validate("tools/github, tools/github-official", "*__force_push")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("matches no tool", result.stdout)

    def test_tool_of_a_server_outside_applies_to_fails(self):
        # delete_file is listed by github-official, not by github.
        result = validate("tools/github", "*__delete_file")
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_server_that_does_not_declare_the_rule_fails(self):
        result = validate("tools/github", "*__merge_pull_request", name="other-rule")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("never attaches", result.stdout)


if __name__ == "__main__":
    unittest.main()
