---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: gmail
  displayName: "Gmail"
  version: "1.1.0"
  description: "Gmail email management. Send, read, search, and organize messages"
  tags: ["google", "gmail", "email", "messaging"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GMAIL"
  setupReason: "Authorized via Composio against your Gmail account. The agent calls execute_composio_tool with GMAIL_* action names (e.g. GMAIL_SEND_EMAIL, GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID, GMAIL_FETCH_EMAILS)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Gmail account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: send_email
    description: "Send an email"
    category: messages
  - name: read_email
    description: "Read a specific email"
    category: messages
  - name: search_emails
    description: "Search emails with query"
    category: messages
  - name: list_threads
    description: "List email threads"
    category: threads
  - name: reply_to_email
    description: "Reply to an email thread"
    category: threads
  - name: create_draft
    description: "Create a draft email"
    category: drafts
  - name: list_labels
    description: "List Gmail labels"
    category: labels
  - name: modify_labels
    description: "Add/remove labels from messages"
    category: labels
---

# Gmail MCP Server

Provides Gmail API tools for bots that send, read, search, and organize email messages.

## Auth Model: Composio (GMAIL)

This server is backed by the Composio GMAIL toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GMAIL_*` action names. The friendly tools above map to these toolkit actions: `send_email` -> `GMAIL_SEND_EMAIL`; `read_email` -> `GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID`; `search_emails` -> `GMAIL_FETCH_EMAILS`; `list_threads` -> `GMAIL_LIST_THREADS`; `reply_to_email` -> `GMAIL_REPLY_TO_THREAD`; `create_draft` -> `GMAIL_CREATE_EMAIL_DRAFT`; `list_labels` -> `GMAIL_LIST_LABELS`; `modify_labels` -> `GMAIL_ADD_LABEL_TO_EMAIL`.

## External Requirements

- A **Gmail account**, connected in Composio under the Gmail toolkit.

## Which Bots Use This

- **sales-pipeline** -- Sends follow-up emails and tracks prospect communication
- **customer-support** -- Reads incoming tickets and sends responses
- **executive-assistant** -- Manages inbox, drafts replies, and organizes messages with labels

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Gmail account under the GMAIL toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Gmail server instance across bots:

```yaml
mcpServers:
  - ref: "tools/gmail"
    reason: "Bots need email access for customer communication and follow-ups"
    config:
      default_label: "INBOX"
```
