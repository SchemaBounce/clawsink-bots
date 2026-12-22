---
apiVersion: clawsink.schemabounce.com/v1
kind: Rule
metadata:
  name: github-safety
  displayName: "GitHub Safety"
  version: "1.1.0"
  description: "A person approves PR merges, file deletions and PR branch updates. The other GitHub points are guidance."
  tags: ["github", "git", "safety"]
  author: "schemabounce"
  license: "MIT"
severity: hard
appliesTo:
  - tools/github
  - tools/github-official
  - tools/github-remote
# Deterministic half of the rule: the platform checks this block before a tool
# call runs. Only honoured on severity: hard. Patterns match the name the agent
# calls, "<server>__<tool>", and tests/rules/validate-manifest.sh fails on a
# pattern that matches no tool of the servers above.
enforce:
  askTools:
    - "*__merge_pull_request"
    # Ask, not deny: the deletion is a commit, so history keeps the file.
    - "*__delete_file"
    # Ask, not deny: it adds the base branch's commits to a pull request branch.
    - "*__update_pull_request_branch"
---

# GitHub Safety

Rules for any agent with GitHub access. It attaches with the `tools/github`, `tools/github-official` and `tools/github-remote` MCP servers. It grants no tool.

## What the platform enforces

A person approves each MCP call to these tools before it runs. A `gh` or `git` command in a code session's shell is not covered.

- `merge_pull_request`
- `delete_file` (`tools/github-official` and `tools/github-remote`)
- `update_pull_request_branch`

While the rule is in force, this also covers a tool with one of these names on any other connected server.

## Guidance to the agent

The platform does not enforce these through this rule. They are instructions in the agent's prompt:

- Do not force-push. A rejected push is a signal to stop and report.
- Do not delete repositories, branches, tags or releases. Route deletions to a person.
- Do not push directly to a protected branch. Changes arrive by pull request.
- Do not merge a pull request the run's instructions did not name.
- Do not edit or delete other authors' comments and reviews.

Rules match tool names, not arguments. A tool that writes to a branch, such as `push_files` or `create_or_update_file`, is not held because it targets a protected branch. Branch protection on GitHub is what blocks that.
