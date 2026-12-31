#!/usr/bin/env python3
"""Each shape core-api cannot read must fail validate_contract.py."""
import json
import pathlib
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from validate_contract import validate  # noqa: E402

BOT = "---\nkind: Bot\nmetadata:\n  name: a\n{}---\nbody\n"


def failures(files):
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in files.items():
            path = pathlib.Path(tmp, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text if isinstance(text, str) else json.dumps(text), encoding="utf-8")
        return validate(pathlib.Path(tmp))[1]


def seed(zone, doc):
    return failures({f"bots/a/data-seeds/{zone}": doc})


class ManifestTest(unittest.TestCase):
    def bot(self, extra):
        return failures({"bots/a/BOT.md": BOT.format(extra)})

    def test_good_manifest(self):
        self.assertEqual(self.bot('messaging:\n  sendsTo:\n    - { to: ["a", "*"] }\n'), [])

    def test_goal_targets(self):
        for target in ('"> 90%"', "{ value: 5 }", "{ value: 0.5 }", "{ value: true }", "{ value: }"):
            with self.subTest(target=target):
                self.assertEqual(self.bot(f"goals:\n  - target: {target}\n"), [])

    def test_bad_manifests(self):
        for extra, want in (
            ("description: [\n", "not valid YAML"),
            ("kind: Bot\n", "repeated key"),
            ("data:\n  entityTypesRead: invoices\n", "must be a list"),
            ("model:\n  maxTokenBudget: lots\n", "whole number"),
            ("workflow: nope\n", "must be a mapping"),
            ("cost:\n  estimatedTokensPerRun: many\n", "whole number"),
            ("workflow:\n  steps:\n    - requiredTools: adl_query\n", "requiredTools: must be a list"),
            ("workflow:\n  steps:\n    - outputs: [{ requiredFields: x }]\n", "requiredFields: must be a list"),
            ("setup:\n  steps:\n    - target: ns\n", "target: must be a mapping"),
            ("plugins:\n  - required: maybe\n", "true or false"),
            ("goals:\n  - target: { value: lots }\n", "value: must be a number"),
            ("goals:\n  - target: { value: [1] }\n", "value: must be a number"),
            ('goals:\n  - target: { value: "5" }\n', "value: must be a number"),
            ("mcpServers:\n  - config: x\n", "config: must be a mapping"),
            ("goals:\n  - metric: { numerator: [a] }\n", "numerator: must be a mapping"),
            ("mcpServers:\n  - ref: tools/nope\n", "tools/nope"),
            ("messaging:\n  listensTo:\n    - { from: [ghost] }\n", "no bot named 'ghost'"),
        ):
            with self.subTest(extra=extra):
                self.assertIn(want, "\n".join(self.bot(extra)))

    def test_null_list_items(self):
        self.assertEqual(self.bot("messaging:\n  sendsTo:\n    -\n"), [])
        self.assertIn("mcpServers[0]", "\n".join(self.bot("mcpServers:\n  -\n")))

    def test_template_nested_shapes(self):
        for extra, want in (
            ("orgChart:\n  escalation: { paths: nope }\n", "paths: must be a list"),
            ("orgChart:\n  domains:\n    - children: [{ children: x }]\n", "children: must be a list"),
        ):
            with self.subTest(extra=extra):
                got = failures({"templates/t/TEMPLATE.md": f"---\n{extra}---\n"})
                self.assertIn(want, "\n".join(got))

    def test_template_shape_and_bare_bot_name(self):
        files = {"bots/a/BOT.md": BOT.format(""), "templates/t/TEMPLATE.md": "---\nbots:\n  - a\n---\n"}
        self.assertEqual(failures(files), [])
        files["templates/t/TEMPLATE.md"] = "---\nnorthStar: []\n---\n"
        self.assertIn("northStar: must be a mapping", "\n".join(failures(files)))

    def test_template_refs(self):
        got = failures({"templates/t/TEMPLATE.md": "---\nbots:\n  - ref: bots/ghost@1.0.0\ndataKits:\n  - ref: data-kits/none\n---\n"})
        self.assertEqual(len(got), 2, got)


class SeedTest(unittest.TestCase):
    def test_good_seeds(self):
        self.assertEqual(seed("zone1-north-star.json", {"seeds": [{"key": "k", "value": {}}]}), [])
        self.assertEqual(seed("zone2-entity-types.json", {"entityTypes": [
            {"name": "x", "fields": {"n": {"type": "number"}}}, {"name": "y", "sampleFields": ["n"]}]}), [])
        self.assertEqual(seed("zone3-initial-memory.json", {"memories": []}), [])

    def test_unreadable_seeds(self):
        for zone, doc, want in (
            ("zone1-north-star.json", {"northStar": {}}, "'seeds' list"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x", "fields": ["n"]}]}, "sampleFields"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x", "fields": {"n": {"type": "integer"}}}]}, "'integer'"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x", "fields": {"n": {"type": "number", "enum": [2]}}}]}, "'enum'"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x", "fields": {"n": {"type": "string", "required": "yes"}}}]}, "'required'"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x", "domain": [], "sampleFields": ["n"]}]}, "'domain'"),
            ("zone1-north-star.json", {"seeds": [{"key": "k", "value": 1, "description": {}}]}, "'description'"),
            ("zone2-entity-types.json", {"entityTypes": [{"name": "x"}]}, "no schema is seeded"),
            ("zone3-initial-memory.json", {"namespaces": []}, "'memories' list"),
            ("zone3-initial-memory.json", {"memories": [{"namespace": "n", "key": "k", "value": {}}]}, "memories[0]"),
            ("zone3-initial-memory.json", "{", "not valid JSON"),
        ):
            with self.subTest(zone=zone, want=want):
                self.assertIn(want, "\n".join(seed(zone, doc)))


if __name__ == "__main__":
    unittest.main()
