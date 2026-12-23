---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-docs
  displayName: "Google Docs"
  version: "1.1.0"
  description: "Google Docs document creation, reading, and editing"
  tags: ["google", "docs", "documents", "writing"]
  category: "files-docs"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLEDOCS"
  setupReason: "Authorized via Composio against your Google Docs account. The agent calls execute_composio_tool with GOOGLEDOCS_* action names (e.g. GOOGLEDOCS_CREATE_DOCUMENT, GOOGLEDOCS_GET_DOCUMENT_BY_ID, GOOGLEDOCS_UPDATE_EXISTING_DOCUMENT)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Google Docs account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: create_document
    description: "Create a new document"
    category: documents
  - name: read_document
    description: "Read document content"
    category: documents
  - name: update_document
    description: "Update document content"
    category: editing
  - name: search_documents
    description: "Search for documents"
    category: search
  - name: insert_text
    description: "Insert text at position"
    category: editing
  - name: delete_content
    description: "Delete content range"
    category: editing
---

# Google Docs MCP Server

Provides Google Docs API tools for bots that create, read, and edit documents.

## Auth Model: Composio (GOOGLEDOCS)

This server is backed by the Composio GOOGLEDOCS toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GOOGLEDOCS_*` action names. The friendly tools above map to these toolkit actions: `create_document` -> `GOOGLEDOCS_CREATE_DOCUMENT`; `read_document` -> `GOOGLEDOCS_GET_DOCUMENT_BY_ID`; `update_document` -> `GOOGLEDOCS_UPDATE_EXISTING_DOCUMENT`; `search_documents` -> `GOOGLEDOCS_SEARCH_DOCUMENTS`; `insert_text` -> `GOOGLEDOCS_INSERT_TEXT_ACTION`; `delete_content` -> `GOOGLEDOCS_DELETE_CONTENT_RANGE`.

## External Requirements

- A **Google Docs account**, connected in Composio under the Google Docs toolkit.

## Which Bots Use This

- **documentation-writer** -- Creates and updates technical documentation in Google Docs
- **executive-assistant** -- Generates reports and meeting summaries as documents
- **blog-writer** -- Drafts blog posts and content in Google Docs for review

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Google Docs account under the GOOGLEDOCS toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Google Docs server instance across bots:

```yaml
mcpServers:
  - ref: "tools/google-docs"
    reason: "Bots need document access for creating reports, docs, and content drafts"
    config:
      default_folder_id: "your-drive-folder-id"
```
