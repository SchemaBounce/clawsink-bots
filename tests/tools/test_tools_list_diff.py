"""Tests for the declared-vs-live tools/list diff in audit-runnability.py."""
import importlib.util
import os
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("audit_runnability", os.path.join(HERE, "audit-runnability.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

FAKE_SERVER = textwrap.dedent(
    """
    import json, sys
    for line in sys.stdin:
        msg = json.loads(line)
        if msg.get("method") == "initialize":
            print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {"protocolVersion": "2024-11-05"}}), flush=True)
        elif msg.get("method") == "tools/list":
            print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": {"tools": [{"name": "alpha"}, {"name": "beta"}]}}), flush=True)
    """
)


def man(*names):
    return {"tools": [{"name": n} for n in names]}


class ToolsListRules(unittest.TestCase):
    def test_matching_lists_pass(self):
        self.assertEqual(audit.tools_list_rules("s", man("alpha", "beta"), ["beta", "alpha"]), [])

    def test_declared_but_not_served_fails(self):
        out = audit.tools_list_rules("s", man("alpha", "ghost"), ["alpha"])
        self.assertEqual([(f.rule, f.level) for f in out], [("declared-tool-not-served", "FAIL")])
        self.assertIn("ghost", out[0].detail)

    def test_served_but_not_declared_warns(self):
        out = audit.tools_list_rules("s", man("alpha"), ["alpha", "extra"])
        self.assertEqual([(f.rule, f.level) for f in out], [("served-tool-not-declared", "WARN")])

    def test_no_live_list_or_no_declared_tools_is_no_verdict(self):
        self.assertEqual(audit.tools_list_rules("s", man("alpha"), None), [])
        self.assertEqual(audit.tools_list_rules("s", {}, ["alpha"]), [])
        self.assertEqual(audit.tools_list_rules("s", man("alpha"), []), [])

    def test_paginated_list_is_no_verdict(self):
        out = '{"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"a"}],"nextCursor":"x"}}'
        self.assertIsNone(audit._parse_tools_list(out))

    def test_parse_ignores_initialize_result_and_noise(self):
        out = 'banner\n{"jsonrpc":"2.0","id":1,"result":{}}\n{"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"a"}]}}'
        self.assertEqual(audit._parse_tools_list(out), ["a"])
        self.assertIsNone(audit._parse_tools_list('{"jsonrpc":"2.0","id":1,"result":{}}'))


class HandshakeEndToEnd(unittest.TestCase):
    def test_handshake_returns_live_tools(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "fake.py")
            with open(path, "w") as fh:
                fh.write(FAKE_SERVER)
            answered, output, _ = audit._handshake([sys.executable, "-I", path], dict(os.environ), timeout=20)
        self.assertTrue(answered)
        self.assertEqual(audit._parse_tools_list(output), ["alpha", "beta"])
        out = audit.tools_list_rules("s", man("alpha", "gone"), audit._parse_tools_list(output))
        self.assertEqual(out[0].rule, "declared-tool-not-served")


if __name__ == "__main__":
    unittest.main()
