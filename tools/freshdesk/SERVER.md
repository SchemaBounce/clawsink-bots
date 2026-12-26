---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: freshdesk
  displayName: "Freshdesk"
  version: "1.1.0"
  description: "Freshdesk helpdesk -- tickets, contacts, agents, and canned responses"
  tags: ["freshdesk", "helpdesk", "support", "tickets"]
  category: "crms-sales"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "FRESHDESK"
  setupReason: "Authorized via Composio against your Freshdesk account. The agent calls execute_composio_tool with FRESHDESK_* action names (e.g. FRESHDESK_GET_TICKETS, FRESHDESK_VIEW_TICKET, FRESHDESK_CREATE_TICKET)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Freshdesk account is then connected inside Composio."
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
  - name: reply_to_ticket
    description: "Reply to a ticket"
    category: tickets
  - name: list_contacts
    description: "List contacts"
    category: contacts
  - name: list_agents
    description: "List agents"
    category: agents
  - name: search_tickets
    description: "Search tickets with query"
    category: tickets
  - name: list_canned_responses
    description: "List canned responses"
    category: agents
---

# Freshdesk MCP Server

Provides Freshdesk helpdesk tools for bots that manage support tickets, track contacts, and coordinate agent responses.

## Auth Model: Composio (FRESHDESK)

This server is backed by the Composio FRESHDESK toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `FRESHDESK_*` action names. The friendly tools above map to these toolkit actions: `list_tickets` -> `FRESHDESK_GET_TICKETS`; `get_ticket` -> `FRESHDESK_VIEW_TICKET`; `create_ticket` -> `FRESHDESK_CREATE_TICKET`; `update_ticket` -> `FRESHDESK_UPDATE_TICKET`; `reply_to_ticket` -> `FRESHDESK_REPLY_TO_TICKET`; `list_contacts` -> `FRESHDESK_GET_CONTACTS`; `list_agents` -> `FRESHDESK_GET_AGENTS`; `search_tickets` -> `FRESHDESK_GET_SEARCH`; `list_canned_responses` -> `FRESHDESK_GET_CANNED_RESPONSE_FOLDERS`.

## External Requirements

- A **Freshdesk account**, connected in Composio under the Freshdesk toolkit.

## Which Bots Use This

- **customer-support** -- Triages tickets, sends replies, and manages support queues

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Freshdesk account under the FRESHDESK toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Freshdesk server instance across bots:

```yaml
mcpServers:
  - ref: "tools/freshdesk"
    reason: "Support bots need Freshdesk access for ticket management"
    config:
      default_group: "Support"
```
