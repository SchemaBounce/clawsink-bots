---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: gmail
  displayName: "Gmail"
  version: "1.0.0"
  description: "Gmail email management. Send, read, search, and organize messages"
  tags: ["google", "gmail", "email", "messaging"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GMAIL"
  setupReason: "Authorized via Composio's managed-OAuth gateway. The agent reaches this service through composio.execute_composio_tool with action names like GMAIL_*."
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
  args: ["-y", "@gongrzhe/server-gmail-autoauth-mcp@1.1.11"]
env:
  # Optional. Leave blank to use your connected account.
  - name: GOOGLE_CLIENT_ID
    description: "Google OAuth client ID"
    required: false
  - name: GOOGLE_CLIENT_SECRET
    description: "Google OAuth client secret"
    required: false
    sensitive: true
  - name: GOOGLE_REDIRECT_URI
    description: "Google OAuth redirect URI"
    required: false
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

## Which Bots Use This

- **sales-pipeline** -- Sends follow-up emails and tracks prospect communication
- **customer-support** -- Reads incoming tickets and sends responses
- **executive-assistant** -- Manages inbox, drafts replies, and organizes messages with labels

## Setup

1. Create a Google Cloud project and enable the Gmail API
2. Create OAuth 2.0 credentials (client ID and secret)
3. Add `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and `GOOGLE_REDIRECT_URI` in the MCP connection setup
4. The server starts automatically when a bot that references it runs

## Team Usage

Add to your TEAM.md to share a single Gmail server instance across bots:

```yaml
mcpServers:
  - ref: "tools/gmail"
    reason: "Bots need email access for customer communication and follow-ups"
    config:
      default_label: "INBOX"
```
