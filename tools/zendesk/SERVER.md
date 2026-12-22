---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: zendesk
  displayName: "Zendesk"
  version: "1.0.0"
  description: "Zendesk support -- tickets, users, organizations, and knowledge base"
  tags: ["zendesk", "support", "helpdesk", "tickets", "customer-service"]
  category: "crms-sales"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "ZENDESK"
  setupReason: "Authorized via Composio's managed-OAuth gateway. The agent reaches this service through composio.execute_composio_tool with action names like ZENDESK_*."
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
  type: "stdio"
  command: "npx"
  args: ["-y", "zendesk-mcp@1.0.0"]
env:
  # Optional. Leave blank to use your connected account.
  - name: ZENDESK_SUBDOMAIN
    description: "Your Zendesk subdomain e.g. mycompany"
    required: false
  - name: ZENDESK_EMAIL
    description: "Zendesk agent email address"
    required: false
  - name: ZENDESK_API_TOKEN
    description: "Zendesk API token"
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

## Which Bots Use This

- **customer-support** -- Triages tickets, responds to customers, and escalates critical issues
- **escalation-coordinator** -- Monitors SLA breaches and routes tickets to the right teams

## Setup

1. Generate a Zendesk API token at Admin Center > Apps and integrations > Zendesk API > Zendesk API Settings
2. Add `ZENDESK_SUBDOMAIN`, `ZENDESK_EMAIL`, and `ZENDESK_API_TOKEN` in the MCP connection setup
3. The server starts automatically when a bot that references it runs

## Team Usage

Add to your TEAM.md to share a single Zendesk server instance across bots:

```yaml
mcpServers:
  - ref: "tools/zendesk"
    reason: "Support bots need Zendesk access for ticket management and customer communication"
    config:
      default_group: "Support"
```
