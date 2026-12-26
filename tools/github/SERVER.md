---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: github
  displayName: "GitHub"
  version: "1.0.0"
  description: "GitHub API tools for issues, pull requests, repos, and actions"
  tags: ["github", "git", "issues", "pull-requests", "ci-cd"]
  category: "project-issue"
  author: "schemabounce"
  license: "MIT"
# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: organization_account
defaultOwnerType: user
supportedOwnerTypes: [user, domain, workspace, agent]
credentialCardinality: multiple_per_owner
supportsDelegatedSharing: true
isolationMode: shared_pool
identityGuidance:
  setup: "Connect with your own GitHub token, or install the SchemaBounce GitHub App for the organization."
  serviceIdentity: "A shared GitHub identity must be the GitHub App installation, never a person's token."
transport:
  type: "stdio"
  command: "npx"
  args: ["-y", "@modelcontextprotocol/server-github@2025.4.8"]
env:
  # Optional. Left blank on a workspace or team connection, the workspace's
  # SchemaBounce GitHub App installation supplies the token.
  - name: GITHUB_PERSONAL_ACCESS_TOKEN
    description: "Optional GitHub token with repo + issues scope. Left blank on a workspace or team connection, this uses your workspace's SchemaBounce GitHub App installation (only the repositories granted to the app). A token acts as that specific GitHub account."
    required: false
    sensitive: true

# Declarative auth + validation + healthProbe.
# These three blocks let the generic validation engine in core-api
# test credentials and probe upstream reachability without per-server
# Go code. Credentials never leave the engine — only the env-var name
# is referenced; the value substitutes at request time.
auth:
  type: http_bearer
  token_env: GITHUB_PERSONAL_ACCESS_TOKEN

validation:
  request:
    method: GET
    url: https://api.github.com/user
  expect:
    status: 200
    extract:
      authenticated_as_field: login
  on_status:
    "401": { state: needs_setup, message: "GitHub rejected the token (401). Check the PAT value and that it has not been revoked." }
    "403": { state: needs_setup, message: "Token lacks required scopes (403). Add 'repo' and 'issues' scopes on the GitHub PAT settings page." }
    "default": { state: failed }
  timeout_ms: 5000

healthProbe:
  request:
    method: GET
    url: https://api.github.com/rate_limit
  expect:
    status: 200
  on_status:
    "default": { state: failed }
  timeout_ms: 3000
  interval_seconds: 300

# Guardrails that travel with this server: any agent granted tools/github
# carries them, whether or not its bot declared them. See rules/README.md.
rules:
  - ref: "rules/github-safety@1.1.0"

# Fail closed on tools the list below does not name: the listing is not the
# runtime tool set, and a version bump can serve new tools. "*" makes any such
# tool run only with the workspace GitHub App credential; the reads with an
# empty entry are exempt. A new tool stays refused for a person's token until
# it is listed here or in tools.
toolRules:
  "*":
    appAuthorOnly: true
  get_file_contents: {}
  get_issue: {}
  get_pull_request: {}
  get_pull_request_comments: {}
  get_pull_request_files: {}
  get_pull_request_reviews: {}
  get_pull_request_status: {}
  list_commits: {}
  list_issues: {}
  list_pull_requests: {}
  search_code: {}
  search_issues: {}
  search_repositories: {}
  search_users: {}

# Tool rules the platform enforces on every call (dec-335):
# appAuthorOnly: runs only with the workspace GitHub App credential (token left
# blank), so GitHub shows the App's bot as the author, never a person.
# refuseArgumentValues: an agent review never approves.
# attributionArgument: the platform appends the run's attribution footer.
tools:
  - name: create_or_update_file
    description: "Create or update a file in a repository"
    category: repos
    appAuthorOnly: true
  - name: search_repositories
    description: "Search GitHub repositories"
    category: repos
  - name: create_repository
    description: "Create a new repository"
    category: repos
    appAuthorOnly: true
  - name: get_file_contents
    description: "Read file contents from a repository"
    category: repos
  - name: push_files
    description: "Push multiple files to a repository"
    category: repos
    appAuthorOnly: true
  - name: create_issue
    description: "Create a new issue"
    category: issues
    appAuthorOnly: true
    attributionArgument: body
    attributionRequired: true
  - name: create_pull_request
    description: "Create a pull request"
    category: pull-requests
    appAuthorOnly: true
    attributionArgument: body
    attributionRequired: true
  - name: fork_repository
    description: "Fork a repository"
    category: repos
    appAuthorOnly: true
  - name: create_branch
    description: "Create a new branch"
    category: repos
    appAuthorOnly: true
  - name: list_issues
    description: "List issues for a repository"
    category: issues
  - name: update_issue
    description: "Update an existing issue"
    category: issues
    appAuthorOnly: true
    attributionArgument: body
  - name: add_issue_comment
    description: "Add a comment to an issue"
    category: issues
    appAuthorOnly: true
    attributionArgument: body
  - name: search_code
    description: "Search code across repositories"
    category: repos
  - name: search_issues
    description: "Search issues and pull requests"
    category: issues
  - name: list_commits
    description: "List commits in a repository"
    category: repos
  - name: get_issue
    description: "Get details of a specific issue"
    category: issues
  - name: get_pull_request
    description: "Get details of a pull request"
    category: pull-requests
  - name: list_pull_requests
    description: "List pull requests for a repository"
    category: pull-requests
  - name: create_pull_request_review
    description: "Submit a review on a pull request"
    category: pull-requests
    appAuthorOnly: true
    refuseArgumentValues:
      event: ["APPROVE"]
    attributionArgument: body
  - name: merge_pull_request
    description: "Merge a pull request"
    category: pull-requests
    appAuthorOnly: true
  - name: get_pull_request_files
    description: "List files changed in a pull request"
    category: pull-requests
  - name: get_pull_request_status
    description: "Get combined status checks for a pull request"
    category: pull-requests
  - name: update_pull_request_branch
    description: "Update a pull request branch with latest base"
    category: pull-requests
    appAuthorOnly: true
  - name: get_pull_request_comments
    description: "Get review comments on a pull request"
    category: pull-requests
  - name: get_pull_request_reviews
    description: "Get reviews on a pull request"
    category: pull-requests
---

# GitHub MCP Server

Provides comprehensive GitHub API tools for bots that manage code, issues, pull requests, and repositories.

## Which Bots Use This

- **devrel** -- Monitors repo stars, issues, contributions, and community activity
- **software-architect** -- Creates branches, PRs, manages issues for architecture work
- **documentation-writer** -- Creates documentation PRs
- **code-reviewer** -- Reviews PRs, adds comments
- **bug-triage** -- Creates bug issues, searches for duplicates
- **release-manager** -- Creates release branches, merges PRs, tags releases
- **release-notes-writer** -- Lists commits and merged PRs for changelogs
- **devops-automator** -- Monitors CI/CD pipelines and GitHub Actions
- **security-agent** -- Scans repos for security vulnerabilities
- **tech-debt-tracker** -- Tracks technical debt across repos
- **blog-writer** -- Publishes posts via PR to content repo

## Setup

1. Create a GitHub Personal Access Token with `repo` and `issues` scopes
2. Add it in the MCP connection setup as `GITHUB_PERSONAL_ACCESS_TOKEN`
3. The server starts automatically when a bot that references it runs

> On a workspace or team connection, `GITHUB_PERSONAL_ACCESS_TOKEN` is optional: leave it blank to use your workspace's SchemaBounce GitHub App installation (only the repositories granted to the app). A token acts as that specific GitHub account. When set, it lives on the MCP connection (encrypted) and is injected by the gateway when a tool runs. The agent is granted the server's tools, not the raw credential, so it cannot read or echo the token. There is nothing else to store.

## Team Usage

Add to your TEAM.md to share a single GitHub server instance across all engineering bots:

```yaml
mcpServers:
  - ref: "tools/github"
    reason: "Engineering bots need GitHub access for code review, issue tracking, and releases"
    config:
      default_org: "your-org"
```
