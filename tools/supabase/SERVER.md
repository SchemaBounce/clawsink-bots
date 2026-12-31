---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: supabase
  displayName: "Supabase"
  version: "1.0.0"
  description: "Supabase's official hosted MCP server. Connect with your Supabase account to manage projects and databases."
  tags: ["database", "postgres", "backend", "edge-functions"]
  category: "developer-tools"
  author: "supabase"
  license: "Proprietary"

# This entry replaces the SUPABASE_ACCESS_TOKEN API-key entry: remote hosted OAuth is the default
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
  url: "https://mcp.supabase.com/mcp"

env: []
---

# Supabase MCP Server

Supabase's official hosted MCP server. Connect with your Supabase account to manage projects and databases.

## How authentication works

1. Click **Connect account** on the Supabase card.
2. A Supabase sign-in window opens. Approve access for the workspace.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

No API key exists for this server. If the connection shows **Reconnect**, the
grant expired or was revoked on the vendor's side; run the connect flow again.

## Notes

- No scopes pin: the client requests the server's advertised default set (which includes the refresh-token scope), so token refresh keeps working.
- Tools are served by the vendor and discovered at session start (organizations, projects, database, and edge functions).
- The consent screen is broad because Supabase advertises granular per-resource scopes; the client requests its advertised default set.
- Replaces the SUPABASE_ACCESS_TOKEN API-key entry. An existing connection shows Reconnect once, then uses OAuth.
