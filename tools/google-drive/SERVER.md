---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-drive
  displayName: "Google Drive"
  version: "1.0.0"
  description: "Google Drive file management. Read, search, and organize files and folders"
  tags: ["google", "drive", "storage", "files", "documents"]
  category: "files-docs"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLEDRIVE"
  setupReason: "Authorized via Composio's managed-OAuth gateway. The agent reaches this service through composio.execute_composio_tool with action names like GOOGLEDRIVE_*."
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
  args: ["-y", "google-drive-mcp@1.2.0"]
env:
  # Optional. Leave blank to use your connected account.
  - name: GOOGLE_CLIENT_ID
    description: "Google OAuth 2.0 client ID"
    required: false
  - name: GOOGLE_CLIENT_SECRET
    description: "Google OAuth 2.0 client secret"
    required: false
    sensitive: true
  - name: GOOGLE_REDIRECT_URI
    description: "OAuth redirect URI"
    required: false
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

## Which Bots Use This

- **executive-assistant** — Organizes files, creates shared folders for projects
- **documentation-writer** — Manages documentation files and shared drives
- **data-analyst** — Reads spreadsheets and data files from Drive

## Setup

1. Create a Google Cloud project and enable the Drive API
2. Create OAuth 2.0 credentials (Desktop or Web application type)
3. Add the credentials in the MCP connection setup
4. The server starts automatically when a bot that references it runs

**Note:** Google Drive requires OAuth authentication. Connect via Composio for managed OAuth, or provide service account credentials for server-to-server access.

## Team Usage

Add to your TEAM.md to share a single Google Drive server instance across all bots:

```yaml
mcpServers:
  - ref: "tools/google-drive"
    reason: "Bots need access to shared Drive files and folders"
```
