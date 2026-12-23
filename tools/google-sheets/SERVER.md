---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-sheets
  displayName: "Google Sheets"
  version: "1.1.0"
  description: "Google Sheets spreadsheet reading, writing, and formula management"
  tags: ["google", "sheets", "spreadsheet", "data"]
  category: "files-docs"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLESHEETS"
  setupReason: "Authorized via Composio against your Google Sheets account. The agent calls execute_composio_tool with GOOGLESHEETS_* action names (e.g. GOOGLESHEETS_BATCH_GET, GOOGLESHEETS_BATCH_UPDATE, GOOGLESHEETS_CREATE_GOOGLE_SHEET1)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Google Sheets account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: read_sheet
    description: "Read data from a sheet range"
    category: sheets
  - name: write_sheet
    description: "Write data to a sheet range"
    category: sheets
  - name: create_spreadsheet
    description: "Create a new spreadsheet"
    category: management
  - name: list_sheets
    description: "List sheets in a spreadsheet"
    category: management
  - name: append_rows
    description: "Append rows to a sheet"
    category: data
  - name: clear_range
    description: "Clear a range of cells"
    category: data
  - name: get_spreadsheet_info
    description: "Get spreadsheet metadata"
    category: management
---

# Google Sheets MCP Server

Provides Google Sheets API tools for bots that read, write, and manage spreadsheet data.

## Auth Model: Composio (GOOGLESHEETS)

This server is backed by the Composio GOOGLESHEETS toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GOOGLESHEETS_*` action names. The friendly tools above map to these toolkit actions: `read_sheet` -> `GOOGLESHEETS_BATCH_GET`; `write_sheet` -> `GOOGLESHEETS_BATCH_UPDATE`; `create_spreadsheet` -> `GOOGLESHEETS_CREATE_GOOGLE_SHEET1`; `list_sheets` -> `GOOGLESHEETS_GET_SHEET_NAMES`; `append_rows` -> `GOOGLESHEETS_SPREADSHEETS_VALUES_APPEND`; `clear_range` -> `GOOGLESHEETS_CLEAR_VALUES`; `get_spreadsheet_info` -> `GOOGLESHEETS_GET_SPREADSHEET_INFO`.

## External Requirements

- A **Google Sheets account**, connected in Composio under the Google Sheets toolkit.

## Which Bots Use This

- **data-analyst** -- Reads and writes reporting data to shared spreadsheets
- **accountant** -- Tracks financial data, budgets, and reconciliation in spreadsheets
- **inventory-tracker** -- Monitors stock levels and updates inventory sheets

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Google Sheets account under the GOOGLESHEETS toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Google Sheets server instance across bots:

```yaml
mcpServers:
  - ref: "tools/google-sheets"
    reason: "Bots need spreadsheet access for reporting and data tracking"
    config:
      default_spreadsheet_id: "your-spreadsheet-id"
```
