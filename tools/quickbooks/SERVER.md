---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: quickbooks
  displayName: "QuickBooks"
  version: "1.1.0"
  description: "QuickBooks Online accounting, invoices, payments, expenses, and reports"
  tags: ["quickbooks", "accounting", "invoices", "payments", "finance"]
  category: "accounting"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "QUICKBOOKS"
  setupReason: "Authorized via Composio against your QuickBooks account. The agent calls execute_composio_tool with QUICKBOOKS_* action names (e.g. QUICKBOOKS_CREATE_INVOICE, QUICKBOOKS_QUERY_INVOICES, QUICKBOOKS_READ_INVOICE)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your QuickBooks account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: create_invoice
    description: "Create an invoice"
    category: invoices
  - name: list_invoices
    description: "List invoices"
    category: invoices
  - name: get_invoice
    description: "Get invoice details"
    category: invoices
  - name: send_invoice
    description: "Email an invoice to customer"
    category: invoices
  - name: create_payment
    description: "Record a payment"
    category: payments
  - name: list_payments
    description: "List payments"
    category: payments
  - name: create_expense
    description: "Create an expense entry"
    category: expenses
  - name: list_expenses
    description: "List expenses"
    category: expenses
  - name: get_profit_loss
    description: "Get profit and loss report"
    category: reports
  - name: get_balance_sheet
    description: "Get balance sheet report"
    category: reports
  - name: list_customers
    description: "List customers"
    category: contacts
  - name: list_vendors
    description: "List vendors"
    category: contacts
---

# QuickBooks MCP Server

Provides QuickBooks Online API tools for bots that manage invoices, payments, expenses, and financial reports.

## Auth Model: Composio (QUICKBOOKS)

This server is backed by the Composio QUICKBOOKS toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `QUICKBOOKS_*` action names. The friendly tools above map to these toolkit actions: `create_invoice` -> `QUICKBOOKS_CREATE_INVOICE`; `list_invoices` -> `QUICKBOOKS_QUERY_INVOICES`; `get_invoice` -> `QUICKBOOKS_READ_INVOICE`; `send_invoice` -> `QUICKBOOKS_SEND_INVOICE`; `create_payment` -> `QUICKBOOKS_CREATE_PAYMENT`; `list_payments` -> `QUICKBOOKS_QUERY_PAYMENTS`; `create_expense` -> `QUICKBOOKS_CREATE_PURCHASE`; `list_expenses` -> `QUICKBOOKS_GET_VENDOR_EXPENSES_REPORT`; `get_profit_loss` -> `QUICKBOOKS_GET_PROFIT_AND_LOSS_REPORT`; `get_balance_sheet` -> `QUICKBOOKS_GET_BALANCE_SHEET_REPORT`; `list_customers` -> `QUICKBOOKS_QUERY_CUSTOMERS`; `list_vendors` -> `QUICKBOOKS_QUERY_VENDORS`.

## External Requirements

- A **QuickBooks account**, connected in Composio under the QuickBooks toolkit.

## Which Bots Use This

- **accountant** -- Creates invoices, tracks expenses, reconciles payments, and generates financial reports
- **executive-assistant** -- Pulls profit/loss and balance sheet reports for leadership reviews

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your QuickBooks account under the QUICKBOOKS toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single QuickBooks server instance across finance bots:

```yaml
mcpServers:
  - ref: "tools/quickbooks"
    reason: "Finance bots need QuickBooks access for invoicing, expense tracking, and reporting"
    config:
      default_currency: "USD"
```
