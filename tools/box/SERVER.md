---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: box
  displayName: "Box"
  version: "1.0.0"
  description: "Box's official hosted MCP server. Search, read, and act on files and folders in your Box account."
  tags: ["box", "files", "storage", "documents", "content"]
  category: "files-docs"
  author: "box"
  license: "Proprietary"

# Box's authorization server has no RFC 8414 metadata and no RFC 7591
# dynamic client registration, so this entry uses the pinned-client path:
# endpoints pinned below, client supplied by the platform (generated from
# Box-issued Integration Credentials). Box gates access by application
# scopes rather than OAuth scope strings, so none are pinned here.
auth:
  type: oauth2_mcp
  client_id_env: BOX_MCP_OAUTH_CLIENT_ID
  client_secret_env: BOX_MCP_OAUTH_CLIENT_SECRET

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
  # Official hosted remote MCP endpoint. Nothing runs in our gateway;
  # sessions connect by URL with the platform-managed bearer token.
  type: "streamable-http"
  url: "https://mcp.box.com/mcp"

env: []
---

# Box MCP Server

Box's official hosted MCP server. Search, read, and act on files and folders in a connected Box account.

## How authentication works

1. Click **Connect account** on the Box card.
2. A Box sign-in window opens. Approve access for the workspace.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents never see the token; it is injected at session start.

If the connection shows **Reconnect**, the grant expired or was revoked on Box's side; run the connect flow again.

## Notes

- Access requires the Box MCP server integration enabled by a Box admin with the ai.readwrite application scope (Enterprise Advanced plan); the connecting user cannot grant this.
- Tools are served by Box and discovered at session start.
