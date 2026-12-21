#!/usr/bin/env python3
"""Every GitHub MCP write tool carries the dec-335 author rules.

dec-335: GitHub content an agent writes is posted as the SchemaBounce GitHub
App's bot with the run's attribution, and an agent review never approves.
The platform enforces this from each tool's declared rules, so a write tool
that misses its rule is a write that posts as a person.

Checks, for tools/github, tools/github-official and tools/github-remote:
  - every write tool (by name, see WRITE) declares appAuthorOnly: true;
  - every review tool refuses event APPROVE;
  - every tool that posts text names the argument the attribution footer
    goes in (see ATTRIBUTION);
  - each server has a "*" default rule with appAuthorOnly, exempts no write
    tool, and has an entry (a rule or an empty exemption) for every tool it
    serves, so a served read is not refused by the default; SERVED_EXTRA
    lists served tools the catalog listing leaves out;
  - github-remote repeats github-official's rules for the same tool names.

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
# Tools that post text, and the argument that holds it (upstream names).
ATTRIBUTION = {
    "add_comment_to_pending_review": "body",
    "add_issue_comment": "body",
    "add_reply_to_pull_request_comment": "body",
    "create_gist": "content",
    "create_issue": "body",
    "create_pull_request": "body",
    "create_pull_request_review": "body",
    "discussion_comment_write": "body",
    "issue_write": "body",
    "pull_request_review_write": "body",
    "update_gist": "content",
    "update_issue": "body",
    "update_pull_request": "body",
}
# Served by the pinned or hosted server but absent from the catalog listing.
SERVED_EXTRA = {
    "github": {"search_users"},
    "github-official": set(),
    "github-remote": {"get_copilot_space", "list_copilot_spaces", "github_support_docs_search"},
}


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
        if name not in rules:
            errors.append(f'{server}: served tool {name} has no entry, so the "*" default refuses it')
        if not WRITE.search(name) or name in NOT_CONTENT:
            continue
        rule = rules.get(name, {})
        if rule.get("appAuthorOnly") is not True:
            errors.append(f"{server}: write tool {name} lacks appAuthorOnly: true")
        if name in REVIEW and "APPROVE" not in (rule.get("refuseArgumentValues") or {}).get("event", []):
            errors.append(f"{server}: review tool {name} does not refuse event APPROVE")
        want = ATTRIBUTION.get(name)
        if want and rule.get("attributionArgument") != want:
            errors.append(f"{server}: {name} posts text but does not set attributionArgument: {want}")
    return errors


def main():
    errors = []
    official_fm = load("github-official")
    official = rules_of(official_fm)
    official_names = [t["name"] for t in official_fm.get("tools") or []]
    for server in ("github", "github-official", "github-remote"):
        fm = load(server)
        rules = rules_of(fm)
        # github-remote lists no tools (GitHub serves them at session start);
        # it serves the official server's tools plus its remote-only ones.
        listed = [t["name"] for t in fm.get("tools") or []] or official_names
        errors += check(server, set(listed) | SERVED_EXTRA[server], rules)
        # The served tool set is not fixed (version bumps, GITHUB_TOOLSETS,
        # GitHub's hosted server): a default rule must refuse every tool it
        # does not name, and only non-write tools may be exempt.
        if rules.get("*", {}).get("appAuthorOnly") is not True:
            errors.append(f'{server}: no "*" default rule with appAuthorOnly: true')
        for name, rule in rules.items():
            if name != "*" and not rule and WRITE.search(name) and name not in NOT_CONTENT:
                errors.append(f"{server}: write tool {name} is exempt from the default rule")
    remote = rules_of(load("github-remote"))
    for name, rule in official.items():
        if name != "*" and remote.get(name) != rule:
            errors.append(f"github-remote: {name} rule differs from github-official's")
    for e in errors:
        print(f"FAIL {e}")
    if errors:
        return 1
    print("PASS GitHub MCP write tools carry the dec-335 author rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
