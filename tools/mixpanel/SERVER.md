---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: mixpanel
  displayName: "Mixpanel"
  version: "1.1.0"
  description: "Mixpanel product analytics, events, funnels, retention, and user profiles"
  tags: ["mixpanel", "analytics", "product", "events", "funnels"]
  category: "analytics"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "MIXPANEL"
  setupReason: "Authorized via Composio against your Mixpanel account. The agent calls execute_composio_tool with MIXPANEL_* action names (e.g. MIXPANEL_JQL_QUERY, MIXPANEL_QUERY_FUNNEL, MIXPANEL_QUERY_RETENTION_REPORT)."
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
  # Remote streamable-HTTP. The scoped, per-connected-account Composio MCP URL
  # is resolved automatically at connection time and stored on the
  # connection's transport_config, where the gateway reads it. There is no
  # local command; sessions connect by URL.
  type: "streamable-http"
env:
  # Optional. Leave blank to use your connected account.
  - name: COMPOSIO_API_KEY
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Mixpanel account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: query_events
    description: "Query events with filters"
    category: events
  - name: get_funnel
    description: "Get funnel conversion data"
    category: funnels
  - name: get_retention
    description: "Get retention data"
    category: retention
  - name: get_user_profile
    description: "Get user profile"
    category: users
  - name: search_users
    description: "Search user profiles"
    category: users
  - name: list_events
    description: "List event names"
    category: events
  - name: get_top_events
    description: "Get top events by volume"
    category: events
---

# Mixpanel MCP Server

Provides Mixpanel product analytics tools for bots that need to query events, analyze funnels, track retention, and explore user profiles.

## Auth Model: Composio (MIXPANEL)

This server is backed by the Composio MIXPANEL toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `MIXPANEL_*` action names. The friendly tools above map to these toolkit actions: `query_events` -> `MIXPANEL_JQL_QUERY`; `get_funnel` -> `MIXPANEL_QUERY_FUNNEL`; `get_retention` -> `MIXPANEL_QUERY_RETENTION_REPORT`; `get_user_profile` -> `MIXPANEL_QUERY_PROFILES`; `search_users` -> `MIXPANEL_QUERY_PROFILES`; `list_events` -> `MIXPANEL_QUERY_MONTHS_TOP_EVENT_NAMES`; `get_top_events` -> `MIXPANEL_QUERY_TOP_EVENTS`.

## External Requirements

- A **Mixpanel account**, connected in Composio under the Mixpanel toolkit.

## Which Bots Use This

- **data-analyst** — Product analytics queries, funnel analysis, and user segmentation
- **marketing-manager** — Campaign performance tracking, user behavior analysis, and conversion funnels

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Mixpanel account under the MIXPANEL toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Mixpanel server instance across bots:

```yaml
mcpServers:
  - ref: "tools/mixpanel"
    reason: "Bots need Mixpanel access for product analytics and user behavior analysis"
    config:
      default_date_range: "30d"
```
