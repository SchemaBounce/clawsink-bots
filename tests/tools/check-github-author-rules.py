#!/usr/bin/env python3
"""Every GitHub MCP write tool carries the dec-335 author rules.

dec-335: GitHub content an agent writes is posted as the SchemaBounce GitHub
App's bot with the run's attribution, and an agent review never approves.
The platform enforces this from each tool's declared rules (core-api#3592),
so a write tool that misses its rule is a write that posts as a person.

Checks, for tools/github, tools/github-official and tools/github-remote:
  - every write tool (by name, see WRITE) declares appAuthorOnly: true;
  - every review tool refuses event APPROVE;
  - github-remote (tools not pinned, served at session start) has a "*"
    default rule with appAuthorOnly, exempts no write tool, and repeats
    github-official's rules for the same upstream tool names.

Notification and star tools are not content and are left out on purpose.
"""
import os
import re
import sys

import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools")
WRITE = re.compile(r"^(create_|update_|add_|push_|merge_|delete_|fork_|assign_|request_)|_write$|^actions_run_trigger$")
NOT_CONTENT = {"manage_notification_subscription", "manage_repository_notification_subscription"}
REVIEW = {"create_pull_request_review", "pull_request_review_write"}


def load(name):
    with open(os.path.join(ROOT, name, "SERVER.md"), encoding="utf-8") as f:
        text = f.read()
    return yaml.safe_load(text.split("---", 2)[1])


def rules_of(fm):
    out = {k: v for k, v in (fm.get("toolRules") or {}).items()}
    for t in fm.get("tools") or []:
        if any(k in t for k in ("appAuthorOnly", "refuseArgumentValues", "attributionArgument", "attributionRequired")):
            out[t["name"]] = {k: t[k] for k in t if k not in ("name", "description", "category")}
    return out


def check(server, names, rules):
    errors = []
    for name in sorted(names):
        if not WRITE.search(name) or name in NOT_CONTENT:
            continue
        rule = rules.get(name, {})
        if rule.get("appAuthorOnly") is not True:
            errors.append(f"{server}: write tool {name} lacks appAuthorOnly: true")
        if name in REVIEW and "APPROVE" not in (rule.get("refuseArgumentValues") or {}).get("event", []):
            errors.append(f"{server}: review tool {name} does not refuse event APPROVE")
    return errors


def main():
    errors = []
    for server in ("github", "github-official"):
        fm = load(server)
        errors += check(server, [t["name"] for t in fm.get("tools") or []], rules_of(fm))
    official_fm = load("github-official")
    official = rules_of(official_fm)
    remote = rules_of(load("github-remote"))
    # The remote server's tools are not pinned: a default rule must refuse
    # every tool it does not name, and only non-write tools may be exempt.
    if remote.get("*", {}).get("appAuthorOnly") is not True:
        errors.append('github-remote: no "*" default rule with appAuthorOnly: true')
    for name, rule in remote.items():
        if name != "*" and not rule and WRITE.search(name) and name not in NOT_CONTENT:
            errors.append(f"github-remote: write tool {name} is exempt from the default rule")
    errors += check("github-remote", [t["name"] for t in official_fm.get("tools") or []], remote)
    for name, rule in official.items():
        if remote.get(name) != rule:
            errors.append(f"github-remote: {name} rule differs from github-official's")
    for e in errors:
        print(f"FAIL {e}")
    if errors:
        return 1
    print("PASS GitHub MCP write tools carry the dec-335 author rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
