---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-drive
  displayName: "Google Drive"
  version: "1.1.0"
  description: "Google Drive file management. Read, search, and organize files and folders"
  tags: ["google", "drive", "storage", "files", "documents"]
  category: "files-docs"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLEDRIVE"
  setupReason: "Authorized via Composio against your Google Drive account. The agent calls execute_composio_tool with GOOGLEDRIVE_* action names (e.g. GOOGLEDRIVE_LIST_FILES, GOOGLEDRIVE_GET_FILE_METADATA, GOOGLEDRIVE_FIND_FILE)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Google Drive account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_files
    description: "List files and folders in a directory"
    category: files
  - name: get_file
    description: "Get file metadata and content"
    category: files
  - name: search_files
    description: "Search for files by name or content"
    category: search
  - name: create_folder
    description: "Create a new folder"
    category: folders
  - name: upload_file
    description: "Upload a file to Google Drive"
    category: files
  - name: move_file
    description: "Move a file to a different folder"
    category: files
---

# Google Drive MCP Server

Provides Google Drive API tools for bots that manage files, documents, and folders.

## Auth Model: Composio (GOOGLEDRIVE)

This server is backed by the Composio GOOGLEDRIVE toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GOOGLEDRIVE_*` action names. The friendly tools above map to these toolkit actions: `list_files` -> `GOOGLEDRIVE_LIST_FILES`; `get_file` -> `GOOGLEDRIVE_GET_FILE_METADATA`; `search_files` -> `GOOGLEDRIVE_FIND_FILE`; `create_folder` -> `GOOGLEDRIVE_CREATE_FOLDER`; `upload_file` -> `GOOGLEDRIVE_UPLOAD_FILE`; `move_file` -> `GOOGLEDRIVE_MOVE_FILE`.

## External Requirements

- A **Google Drive account**, connected in Composio under the Google Drive toolkit.

## Which Bots Use This

- **executive-assistant** — Organizes files, creates shared folders for projects
- **documentation-writer** — Manages documentation files and shared drives
- **data-analyst** — Reads spreadsheets and data files from Drive

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Google Drive account under the GOOGLEDRIVE toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Google Drive server instance across all bots:

```yaml
mcpServers:
  - ref: "tools/google-drive"
    reason: "Bots need access to shared Drive files and folders"
```
