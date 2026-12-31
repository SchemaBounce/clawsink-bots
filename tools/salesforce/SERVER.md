---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: salesforce
  displayName: "Salesforce"
  version: "1.1.0"
  description: "Salesforce CRM, accounts, contacts, opportunities, and cases"
  tags: ["salesforce", "crm", "sales", "leads", "opportunities"]
  category: "crms-sales"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "SALESFORCE"
  setupReason: "Authorized via Composio against your Salesforce account. The agent calls execute_composio_tool with SALESFORCE_* action names (e.g. SALESFORCE_EXECUTE_SOQL_QUERY, SALESFORCE_SEARCH_ACCOUNTS, SALESFORCE_GET_ACCOUNT)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Salesforce account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: query_soql
    description: "Run a SOQL query"
    category: search
  - name: list_accounts
    description: "List accounts"
    category: accounts
  - name: get_account
    description: "Get account details"
    category: accounts
  - name: create_account
    description: "Create an account"
    category: accounts
  - name: list_contacts
    description: "List contacts"
    category: contacts
  - name: list_opportunities
    description: "List opportunities"
    category: opportunities
  - name: create_opportunity
    description: "Create an opportunity"
    category: opportunities
  - name: update_opportunity
    description: "Update an opportunity"
    category: opportunities
  - name: list_cases
    description: "List support cases"
    category: cases
  - name: create_case
    description: "Create a support case"
    category: cases
  - name: search
    description: "Run a SOSL search"
    category: search
---

# Salesforce MCP Server

Provides Salesforce CRM tools for bots that manage accounts, contacts, opportunities, and support cases.

## Auth Model: Composio (SALESFORCE)

This server is backed by the Composio SALESFORCE toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `SALESFORCE_*` action names. The friendly tools above map to these toolkit actions: `query_soql` -> `SALESFORCE_EXECUTE_SOQL_QUERY`; `list_accounts` -> `SALESFORCE_SEARCH_ACCOUNTS`; `get_account` -> `SALESFORCE_GET_ACCOUNT`; `create_account` -> `SALESFORCE_CREATE_ACCOUNT`; `list_contacts` -> `SALESFORCE_SEARCH_CONTACTS`; `list_opportunities` -> `SALESFORCE_SEARCH_OPPORTUNITIES`; `create_opportunity` -> `SALESFORCE_CREATE_OPPORTUNITY`; `update_opportunity` -> `SALESFORCE_UPDATE_OPPORTUNITY`; `list_cases` -> `SALESFORCE_EXECUTE_SOQL_QUERY`; `create_case` -> `SALESFORCE_CREATE_A_RECORD`; `search` -> `SALESFORCE_EXECUTE_SOSL_SEARCH`.

Note: `list_cases` and `query_soql` take a SOQL string; the `list_accounts`, `list_contacts`, and `list_opportunities` tools use the toolkit search actions.

## External Requirements

- A **Salesforce account**, connected in Composio under the Salesforce toolkit.

## Which Bots Use This

- **sales-pipeline** -- Opportunity tracking, account management, and SOQL queries for pipeline analytics
- **customer-support** -- Case creation, contact lookup, and account health monitoring

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Salesforce account under the SALESFORCE toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Salesforce server instance across sales and support bots:

```yaml
mcpServers:
  - ref: "tools/salesforce"
    reason: "Sales and support bots need Salesforce access for CRM data and case management"
    config:
      default_api_version: "v59.0"
```
