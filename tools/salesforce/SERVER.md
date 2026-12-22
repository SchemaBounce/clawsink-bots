---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: salesforce
  displayName: "Salesforce"
  version: "1.0.0"
  description: "Salesforce CRM, accounts, contacts, opportunities, and cases"
  tags: ["salesforce", "crm", "sales", "leads", "opportunities"]
  category: "crms-sales"
  author: "schemabounce"
  license: "MIT"
# AUTH LIMITATION: The official @salesforce/mcp server does not support managed
# OAuth or an env-var access token. It authorizes against an org you have
# logged into locally via the Salesforce CLI (`sf org login web`). This entry
# is not yet an end-to-end managed connection.
auth:
  method: "composio"
  composioToolkit: "SALESFORCE"
  setupReason: "Managed OAuth via Composio is planned. Today the underlying official server uses local Salesforce CLI org authorization instead."
# Uses the official Salesforce DX MCP Server: npm @salesforce/mcp (stdio
# transport). Source: https://github.com/salesforcecli/mcp, maintained by
# Salesforce (Apache-2.0).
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
  args: ["-y", "@salesforce/mcp@0.30.12", "--orgs", "DEFAULT_TARGET_ORG", "--toolsets", "all"]
env:
  - name: SF_MCP_AUTH
    description: "Local Salesforce CLI org authorization is required before launch: run `sf org login web` to authorize the target org. The server reads CLI-stored org credentials; it does not accept an access token via env var. This is a setup prerequisite, not a secret value to inject."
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

Provides Salesforce CRM tools for bots that manage accounts, contacts, opportunities, and support cases. Backed by the official Salesforce DX MCP Server (`@salesforce/mcp`, stdio transport).

> Auth limitation: the official server authenticates against an org you have logged into locally with the Salesforce CLI (`sf org login web`). It does not use managed OAuth or an env-var access token, so this connection is not yet end-to-end managed in a SchemaBounce workspace.

## Which Bots Use This

- **sales-pipeline** -- Opportunity tracking, account management, and SOQL queries for pipeline analytics
- **customer-support** -- Case creation, contact lookup, and account health monitoring

## Setup

1. Install the Salesforce CLI and authorize your org: `sf org login web`
2. Confirm the org is the default target (`sf config set target-org <alias>`) so `--orgs DEFAULT_TARGET_ORG` resolves
3. The runtime launches the server via `npx -y @salesforce/mcp@0.30.12 --orgs DEFAULT_TARGET_ORG --toolsets all`
4. The server reads CLI-stored org credentials at launch (no access token env var)

Note: this requires the Salesforce CLI and a local org login on the host running the server. It is not yet wired to Composio managed-OAuth or to a Salesforce-hosted remote endpoint with a public URL.

## Team Usage

Add to your TEAM.md to share a single Salesforce server instance across sales and support bots:

```yaml
mcpServers:
  - ref: "tools/salesforce"
    reason: "Sales and support bots need Salesforce access for CRM data and case management"
    config:
      default_api_version: "v59.0"
```
