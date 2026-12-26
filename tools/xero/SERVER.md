---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: xero
  displayName: "Xero"
  version: "1.1.0"
  description: "Xero accounting, invoices, contacts, bank transactions, and reports"
  tags: ["xero", "accounting", "invoices", "finance", "bookkeeping"]
  category: "accounting"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "XERO"
  setupReason: "Authorized via Composio against your Xero account. The agent calls execute_composio_tool with XERO_* action names (e.g. XERO_CREATE_INVOICE, XERO_LIST_INVOICES, XERO_GET_INVOICE)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Xero account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: create_invoice
    description: "Create a sales invoice"
    category: invoices
  - name: list_invoices
    description: "List invoices"
    category: invoices
  - name: get_invoice
    description: "Get invoice details"
    category: invoices
  - name: list_contacts
    description: "List contacts"
    category: contacts
  - name: create_contact
    description: "Create a contact"
    category: contacts
  - name: list_bank_transactions
    description: "List bank transactions"
    category: banking
  - name: create_bill
    description: "Create a bill/accounts payable"
    category: invoices
  - name: get_profit_loss
    description: "Get profit and loss report"
    category: reports
  - name: get_balance_sheet
    description: "Get balance sheet"
    category: reports
  - name: list_accounts
    description: "List chart of accounts"
    category: accounts
---

# Xero MCP Server

Provides Xero accounting tools for bots that manage invoicing, contacts, bank transactions, and financial reporting.

## Auth Model: Composio (XERO)

This server is backed by the Composio XERO toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `XERO_*` action names. The friendly tools above map to these toolkit actions: `create_invoice` -> `XERO_CREATE_INVOICE`; `list_invoices` -> `XERO_LIST_INVOICES`; `get_invoice` -> `XERO_GET_INVOICE`; `list_contacts` -> `XERO_GET_CONTACTS`; `create_contact` -> `XERO_CREATE_CONTACT`; `list_bank_transactions` -> `XERO_LIST_BANK_TRANSACTIONS`; `create_bill` -> `XERO_CREATE_INVOICE`; `get_profit_loss` -> `XERO_GET_PROFIT_LOSS_REPORT`; `get_balance_sheet` -> `XERO_GET_BALANCE_SHEET_REPORT`; `list_accounts` -> `XERO_LIST_ACCOUNTS`.

Note: `create_bill` calls `XERO_CREATE_INVOICE` and must set the invoice Type to `ACCPAY` (a supplier bill).

## External Requirements

- A **Xero account**, connected in Composio under the Xero toolkit.

## Which Bots Use This

- **accountant** -- Invoicing, bill creation, bank transaction reconciliation, and financial reports (P&L, balance sheet)
- **executive-assistant** -- Financial summaries, outstanding invoice tracking, and cash flow visibility

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Xero account under the XERO toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Xero server instance across finance bots:

```yaml
mcpServers:
  - ref: "tools/xero"
    reason: "Finance bots need Xero access for invoicing, reporting, and bookkeeping"
    config:
      default_currency: "USD"
```
