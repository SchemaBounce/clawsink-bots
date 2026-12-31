---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: notion
  displayName: "Notion"
  version: "1.0.0"
  description: "Notion's official hosted MCP server. Connect with your Notion account; no API key or Composio setup."
  tags: ["notes", "docs", "wiki", "knowledge-base", "productivity"]
  category: "productivity"
  author: "notion"
  license: "Proprietary"

# This entry replaces the Composio-routed Notion toolkit: remote hosted OAuth is the default
# so we no longer pay Composio for managed auth. Existing connections keep
# their serverRef and reconnect once via the OAuth flow.
# MCP-spec OAuth 2.1 (RFC 9728 challenge + RFC 8414 discovery + RFC 7591 DCR),
# the same generic flow as freee and Notion. No pasted credential: the platform
# runs the consent flow against the vendor's own authorization server and keeps
# the access token fresh. The env spec is empty on purpose.
auth:
  type: oauth2_mcp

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
  url: "https://mcp.notion.com/mcp"

env: []
---

# Notion MCP Server

Notion's official hosted MCP server. Connect with your Notion account; no API key or Composio setup.

## How authentication works

1. Click **Connect account** on the Notion card.
2. A Notion sign-in window opens. Approve access for the workspace.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

No API key exists for this server. If the connection shows **Reconnect**, the
grant expired or was revoked on the vendor's side; run the connect flow again.

## Notes

- No scopes pin: the client requests the server's advertised default set (which includes the refresh-token scope), so token refresh keeps working.
- Tools are served by the vendor and discovered at session start (search, pages, databases, and comments).
- Replaces the Composio-routed Notion toolkit. An existing connection shows Reconnect once, then uses OAuth.
