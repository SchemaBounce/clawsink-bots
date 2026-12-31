---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: schemabounce
  displayName: "SchemaBounce"
  version: "1.0.0"
  description: "SchemaBounce platform, workspaces, pipelines, schemas, drift, ADL, and analytics"
  tags: ["schemabounce", "platform", "pipelines", "schemas", "drift", "adl", "analytics"]
  category: "platform"
  author: "schemabounce"
  license: "MIT"
# Machine-to-machine OAuth 2.0 client_credentials grant (RFC 6749 §4.4): the
# gateway exchanges KOLUMN_CLIENT_ID/KOLUMN_CLIENT_SECRET at the platform's
# own token endpoint for a bearer access token, caches it, and re-exchanges
# once on a mid-session 401. This is the SAME generic oauth2_client_credentials
# mechanism any MCP server (curated or a customer's own custom/BYO definition)
# can declare — nothing below is specific to this server beyond the token URL
# and credential env names.
auth:
  type: oauth2_client_credentials
  token_url: "${SCHEMABOUNCE_MCP_URL}/api/v1/oauth/token"
  client_id_env: KOLUMN_CLIENT_ID
  client_secret_env: KOLUMN_CLIENT_SECRET

# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: service_account
defaultOwnerType: user
supportedOwnerTypes: [user, domain, workspace, agent]
credentialCardinality: multiple_per_owner
supportsDelegatedSharing: true
isolationMode: shared_pool
identityGuidance:
  setup: "Create an OAuth client for the workspace."
  serviceIdentity: "Use a dedicated client for the workspace; never reuse a person's session."
transport:
  type: "streamable-http"
  url: "${SCHEMABOUNCE_MCP_URL}/mcp"
env:
  - name: SCHEMABOUNCE_MCP_URL
    description: "SchemaBounce MCP service URL (managed by platform)"
    required: true
    sensitive: false
  - name: KOLUMN_CLIENT_ID
    description: "SchemaBounce service account client ID"
    required: true
    sensitive: true
  - name: KOLUMN_CLIENT_SECRET
    description: "SchemaBounce service account client secret"
    required: true
    sensitive: true
tools:
  - name: sb_workspace
    description: "Workspaces and members. Actions: list, inspect, provision, archive, member_list, member_add, member_remove, member_update_role"
    category: workspaces
  - name: sb_env
    description: "Environments. Actions: list, create, update, delete, promote"
    category: environments
  - name: sb_route
    description: "Pipeline routes. Actions: list, inspect, create, update, lifecycle"
    category: pipeline
  - name: sb_source
    description: "CDC sources. Actions: inspect, list, create, update, delete, test, discover, cdc_resync"
    category: sources
  - name: sb_sink
    description: "Sinks (env-scoped). Actions: list, create, update, delete, test"
    category: sinks
  - name: sb_schema
    description: "Schema, drift, catalog, and queries. Actions: state, drift_report, drift_resolve, catalog_search, query_run"
    category: schema
  - name: sb_credential
    description: "Service accounts, API keys, OAuth clients, and env secrets. Actions: list, create_sa, update_sa, delete_sa, create_api_key, revoke_api_key, create_oauth_client, revoke_oauth_client, rotate, secret_list, secret_create, secret_update, secret_delete, secret_rotate"
    category: credentials
  - name: sb_adl
    description: "Agent Data Layer data plane. Actions: status, records_query, records_get, records_upsert, records_delete, bulk_upsert, bulk_delete, memory_get, memory_set, memory_delete, memory_list_namespaces, memory_list_keys, memory_log, graph_add_edge, graph_list_edges, graph_delete_edge, graph_neighbors, search"
    category: adl
  - name: sb_agent
    description: "Agents: manage, lifecycle, runs, sessions, proposals. Actions: manage_list, manage_get, manage_create, manage_update, manage_move, manage_delete, chat, lifecycle_enable, lifecycle_disable, lifecycle_resume, lifecycle_restore, lifecycle_set_run_mode, run, runs_list_all, runs_list, runs_get, runs_usage, runs_sync_status, whoami, sessions_list, sessions_messages, sessions_end, proposals_list, proposals_approve, proposals_reject"
    category: agents
  - name: sb_marketplace
    description: "Marketplace browse + activation. Actions: list_bots, list_teams, list_tools, activate_bot, activate_team, hot_swap_skills"
    category: agents
  - name: sb_builder
    description: "Builder Hub (the builder side of the marketplace), acting as the signed-in person. Actions: home, automations_list, automation_get, automation_update, results_list, results_add, results_update, results_delete, version_publish, version_withdraw, offer_update, workspace_exportable, workspace_import, repull, drafts_list, draft_publish, customers_list, health, team_list, invite_create, invite_revoke, member_role_set, member_remove, payouts, refund, profit_share_get, profit_share_set"
    category: agents
  - name: sb_access
    description: "Agent permissions end-to-end. Actions: connection_create, connection_list, connection_get, connection_delete, connection_validate, grant, revoke, list_grants, set_tool_allowlist, policy_get, policy_set, policy_check, list_policy_actions, store_secret, secret_status"
    category: agents
  - name: sb_automation
    description: "Automation: inspect, schedules, workflows, LLM keys. Actions: inspect, schedule_list, schedule_create, schedule_update, schedule_delete, workflow_list, workflow_get, workflow_create, workflow_update, workflow_delete, workflow_trigger, workflow_runs, llm_list, llm_set, llm_verify, llm_delete, llm_models, llm_get_billing, llm_set_billing"
    category: automation
  - name: sb_audit
    description: "Workspace audit log. Actions: search, export"
    category: audit
  - name: sb_billing
    description: "Billing. Actions: inspect, plans, change_plan, add_addon, remove_addon, checkout_url, portal_url, spend_limits_get, spend_limits_set, credits_ledger, credits_usage, rate_card (what each model costs and what each *_latest alias resolves to right now, from the platform rate table)"
    category: billing
  - name: sb_ops
    description: "Ops: ADL files, SSO config, and A2A dispatch. Actions: files_list, files_get, files_get_content, files_upload, files_delete, sso_status, sso_connection_create, sso_connection_update, sso_connection_delete, sso_mappings_list, sso_mapping_upsert, sso_mapping_delete, a2a_agent_card, a2a_rpc"
    category: ops
  - name: sb_decision
    description: "Decision records. Actions: propose (create a decision proposal; the server assigns the next dec-NNN id and records the proposer, it never overwrites a record, and only a person with decide permission accepts or rejects it)"
    category: decisions
  - name: sb_code_session
    description: "Code sessions. Actions: list, create, status, context, result, summary, wait, diff, execute, push, pause, resume, complete, cancel, interrupt, rerun, continue, publish, close_out, approvals_respond, compute_budget, metrics, events, handoff, transcript_upload, hygiene_start, hygiene_list, hygiene_get"
    category: agents
  - name: sb_inbox
    description: "Pending approvals, decisions and agent questions. Actions: pending, agent_question_answer, action_approve, action_reject, decision_accept, decision_reject, pipeline_proposal_approve, pipeline_proposal_reject, file_grant_decide, notification_prefs_get, notification_prefs_set, escalations_list, escalation_respond, escalation_rules_list, escalation_rule_create, escalation_rule_delete"
    category: inbox
  - name: sb_metrics
    description: "Dashboards, outcome metrics, goals, bets and work done. Actions: overview, activity, compliance, analytics, domain_health, domain_metrics_query, outcome_catalog, outcome_list, outcome_get, outcome_declare, outcome_snapshot, goals_list, goal_get, goals_tree, north_star_get, goal_create, goal_update, bets_list, bet_get, work_done_get, work_done_items, work_kinds, work_kinds_set"
    category: metrics
  - name: sb_integrations
    description: "External integrations. Actions: channel_connections_list, channel_connection_delete, channel_targets_list, binding_list, binding_create, binding_delete, binding_pause, binding_resume, binding_update, channel_test_send, binding_senders_list, binding_sender_add, binding_sender_remove, github_connections_list, github_connection_delete, github_installations_list, github_repos_list, github_repo_bind, github_repo_unbind, github_repo_health, atlassian_status, atlassian_disconnect, email_identities_list, email_identity_create, email_identity_pause, email_identity_resume, email_identity_delete, vpn_list, vpn_get, vpn_create, vpn_delete, personal_tokens_list, personal_token_create, personal_token_revoke, connect_url, taskboard_sync"
    category: integrations
---

# SchemaBounce MCP Server

Provides full read/write access to the SchemaBounce platform for agents that manage workspaces, monitor pipelines, track schema drift, query analytics, and interact with the Agent Data Layer.

This is the **core platform MCP server** with 21 tools, one per area, each selected by an `action` argument. Every bot deployed on SchemaBounce can reach their workspace's data through these tools.

## Which Bots Use This

- **sre-devops** — Monitor pipeline health, check environment status, query audit logs
- **data-analyst** — Execute read-only SQL queries, search the schema catalog, query usage metrics
- **executive-assistant** — Get workspace overviews, agent insights, usage analytics

## Setup

This server is managed by the SchemaBounce platform. Agents deployed in a workspace automatically receive credentials via the runtime environment. No manual setup required.

For external access (CI/CD, scripts), create a Service Account in Workspace Settings:

1. Navigate to Workspace Settings > Service Accounts
2. Create a service account with appropriate permissions
3. Use the client ID and secret as `KOLUMN_CLIENT_ID` and `KOLUMN_CLIENT_SECRET`

The platform exchanges those credentials for a short-lived access token
automatically (OAuth 2.0 client_credentials) and refreshes it as needed — the
client ID and secret are the only values to paste; nothing else to configure.

## Team Usage

All bots implicitly have access to ADL tools. For platform-level operations, add explicitly:

```yaml
mcpServers:
  - ref: "tools/schemabounce"
    reason: "Access workspace analytics, pipeline health, and schema drift reports"
```
