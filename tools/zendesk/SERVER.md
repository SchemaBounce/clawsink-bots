---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: zendesk
  displayName: "Zendesk"
  version: "1.1.0"
  description: "Zendesk support -- tickets, users, organizations, and knowledge base"
  tags: ["zendesk", "support", "helpdesk", "tickets", "customer-service"]
  category: "crms-sales"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "ZENDESK"
  setupReason: "Authorized via Composio against your Zendesk account. The agent calls execute_composio_tool with ZENDESK_* action names (e.g. ZENDESK_LIST_ZENDESK_TICKETS, ZENDESK_GET_ZENDESK_TICKET_BY_ID, ZENDESK_CREATE_ZENDESK_TICKET)."
# Zendesk uses HTTP Basic with "<email>/token" as the username (literal
# /token suffix appended to the email) and the API token as password. This
# username format is not yet supported by connection validation, so Zendesk
# shows health_state='unverified' rather than a false confirmation.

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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Zendesk account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_tickets
    description: "List tickets with optional filters"
    category: tickets
  - name: get_ticket
    description: "Get a ticket by ID"
    category: tickets
  - name: create_ticket
    description: "Create a new ticket"
    category: tickets
  - name: update_ticket
    description: "Update an existing ticket"
    category: tickets
  - name: search_tickets
    description: "Search tickets with query"
    category: tickets
  - name: list_users
    description: "List users"
    category: users
  - name: list_organizations
    description: "List organizations"
    category: organizations
  - name: search_articles
    description: "Search knowledge base articles"
    category: knowledge-base
  - name: list_groups
    description: "List agent groups"
    category: users
  - name: add_comment
    description: "Add a comment to a ticket"
    category: tickets
---

# Zendesk MCP Server

Provides Zendesk support tools for bots that manage tickets, monitor customer issues, and search knowledge base articles.

## Auth Model: Composio (ZENDESK)

This server is backed by the Composio ZENDESK toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `ZENDESK_*` action names. The friendly tools above map to these toolkit actions: `list_tickets` -> `ZENDESK_LIST_ZENDESK_TICKETS`; `get_ticket` -> `ZENDESK_GET_ZENDESK_TICKET_BY_ID`; `create_ticket` -> `ZENDESK_CREATE_ZENDESK_TICKET`; `update_ticket` -> `ZENDESK_UPDATE_ZENDESK_TICKET`; `search_tickets` -> `ZENDESK_SEARCH_ZENDESK`; `list_users` -> `ZENDESK_LIST_USERS`; `list_organizations` -> `ZENDESK_GET_ALL_ZENDESK_ORGANIZATIONS`; `search_articles` -> `ZENDESK_SEARCH_HELP_CENTER_ARTICLES`; `list_groups` -> `ZENDESK_LIST_GROUPS`; `add_comment` -> `ZENDESK_UPDATE_ZENDESK_TICKET`.

## External Requirements

- A **Zendesk account**, connected in Composio under the Zendesk toolkit.

## Which Bots Use This

- **customer-support** -- Triages tickets, responds to customers, and escalates critical issues
- **escalation-coordinator** -- Monitors SLA breaches and routes tickets to the right teams

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Zendesk account under the ZENDESK toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Zendesk server instance across bots:

```yaml
mcpServers:
  - ref: "tools/zendesk"
    reason: "Support bots need Zendesk access for ticket management and customer communication"
    config:
      default_group: "Support"
```
