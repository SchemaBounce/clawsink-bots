---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: github-remote
  displayName: "GitHub (hosted)"
  version: "1.0.0"
  description: "GitHub's official hosted MCP server. Connect with your GitHub account; no personal access token to paste."
  tags: ["git", "repos", "issues", "pull-requests", "actions", "engineering"]
  category: "developer-tools"
  author: "github"
  license: "Proprietary"

# GitHub's authorization server has no RFC 8414 metadata and no RFC 7591
# dynamic client registration, so this entry uses the pinned-client path:
# endpoints pinned below, client supplied by the platform. Scopes are omitted
# on purpose: a GitHub App's permissions come from the app configuration, and
# GitHub ignores the scope parameter for App authorizations.
auth:
  type: oauth2_mcp
  client_id_env: GH_MCP_CLIENT_ID
  client_secret_env: GH_MCP_CLIENT_SECRET
  authorization_endpoint: "https://github.com/login/oauth/authorize"
  token_endpoint: "https://github.com/login/oauth/access_token"

# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: user_account
defaultOwnerType: user
supportedOwnerTypes: [user, agent]
credentialCardinality: one_per_owner
supportsDelegatedSharing: true
isolationMode: shared_pool
transport:
  # Official hosted remote MCP endpoint. Nothing runs in our gateway;
  # sessions connect by URL with the platform-managed bearer token.
  type: "streamable-http"
  url: "https://api.githubcopilot.com/mcp/"

env: []

# Guardrails that travel with this server: any agent granted tools/github-remote
# carries them, whether or not its bot declared them. See rules/README.md.
rules:
  - ref: "rules/github-safety@1.1.0"

# Tool rules the platform enforces on every call (dec-335). GitHub serves this
# server's tools at session start and adds new ones without a release, so the
# "*" rule covers every tool not named here: it runs only with the workspace
# GitHub App credential. This connection holds a person's OAuth grant, so every
# such call is refused and the agent is pointed at the built-in GitHub tools.
# Tools with an empty entry are exempt: reads, and notification and star
# actions, which are not content. A tool GitHub adds later stays refused until
# it is listed here. Names are the github/github-mcp-server names.
toolRules:
  "*":
    appAuthorOnly: true
  actions_get: {}
  actions_list: {}
  dismiss_notification: {}
  get_code_scanning_alert: {}
  get_commit: {}
  get_copilot_space: {}
  get_dependabot_alert: {}
  get_discussion: {}
  get_discussion_comments: {}
  get_file_contents: {}
  get_gist: {}
  get_global_security_advisory: {}
  get_job_logs: {}
  get_label: {}
  get_latest_release: {}
  get_me: {}
  get_notification_details: {}
  get_release_by_tag: {}
  get_repository_tree: {}
  get_secret_scanning_alert: {}
  get_tag: {}
  get_team_members: {}
  get_teams: {}
  github_support_docs_search: {}
  issue_read: {}
  list_branches: {}
  list_code_scanning_alerts: {}
  list_commits: {}
  list_copilot_spaces: {}
  list_dependabot_alerts: {}
  list_discussion_categories: {}
  list_discussions: {}
  list_gists: {}
  list_global_security_advisories: {}
  list_issue_types: {}
  list_issues: {}
  list_label: {}
  list_notifications: {}
  list_org_repository_security_advisories: {}
  list_pull_requests: {}
  list_releases: {}
  list_repository_collaborators: {}
  list_repository_security_advisories: {}
  list_secret_scanning_alerts: {}
  list_starred_repositories: {}
  list_tags: {}
  manage_notification_subscription: {}
  manage_repository_notification_subscription: {}
  mark_all_notifications_read: {}
  projects_get: {}
  projects_list: {}
  pull_request_read: {}
  search_code: {}
  search_commits: {}
  search_issues: {}
  search_orgs: {}
  search_pull_requests: {}
  search_repositories: {}
  search_users: {}
  star_repository: {}
  unstar_repository: {}
  actions_run_trigger:
    appAuthorOnly: true
  add_comment_to_pending_review:
    appAuthorOnly: true
    attributionArgument: body
  add_issue_comment:
    appAuthorOnly: true
    attributionArgument: body
  add_reply_to_pull_request_comment:
    appAuthorOnly: true
    attributionArgument: body
  assign_copilot_to_issue:
    appAuthorOnly: true
  create_branch:
    appAuthorOnly: true
  create_gist:
    appAuthorOnly: true
    attributionArgument: content
  create_or_update_file:
    appAuthorOnly: true
  create_pull_request:
    appAuthorOnly: true
    attributionArgument: body
    attributionRequired: true
  create_repository:
    appAuthorOnly: true
  delete_file:
    appAuthorOnly: true
  # Named so rules/github-safety can deny it.
  delete_repository:
    appAuthorOnly: true
  discussion_comment_write:
    appAuthorOnly: true
    attributionArgument: body
  fork_repository:
    appAuthorOnly: true
  issue_write:
    appAuthorOnly: true
    attributionArgument: body
  label_write:
    appAuthorOnly: true
  merge_pull_request:
    appAuthorOnly: true
  projects_write:
    appAuthorOnly: true
  pull_request_review_write:
    appAuthorOnly: true
    refuseArgumentValues:
      event: [APPROVE]
    attributionArgument: body
  push_files:
    appAuthorOnly: true
  request_copilot_review:
    appAuthorOnly: true
  sub_issue_write:
    appAuthorOnly: true
  update_gist:
    appAuthorOnly: true
    attributionArgument: content
  update_pull_request:
    appAuthorOnly: true
    attributionArgument: body
  update_pull_request_branch:
    appAuthorOnly: true
---

# GitHub MCP Server (hosted)

GitHub's official hosted MCP server. Connect with your GitHub account; no personal access token to paste.

## How authentication works

1. Click **Connect account** on the GitHub (hosted) card.
2. A GitHub sign-in window opens. Approve access for the workspace.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

If the connection shows **Reconnect**, the grant expired or was revoked on
GitHub's side; run the connect flow again.

## How this differs from the "github" tool

The existing `github` tool runs GitHub's MCP server inside the platform gateway
and authenticates with a personal access token (or your connected GitHub from
Code, Repositories). This entry connects to GitHub's own hosted server
at `api.githubcopilot.com` instead: GitHub operates the server, tools update as
GitHub ships them, and auth is a one-click account connection.

## Notes

- Access rights come from the SchemaBounce GitHub App's permissions and the
  repositories you grant during consent.
- Tools are served by GitHub and discovered at session start (repos, issues,
  pull requests, actions, code search).
