---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: val-town
  displayName: "Val Town"
  version: "1.0.0"
  description: "Val Town's official hosted MCP server. Create and run Val Town vals, manage projects and scheduled functions with your Val Town account."
  tags: ["val-town", "serverless", "javascript", "functions"]
  category: "developer-tools"
  author: "val-town"
  license: "Proprietary"

# MCP-spec OAuth 2.1 (RFC 9728 challenge + RFC 8414 discovery + RFC 7591 DCR),
# live-probed 2026-07-16 (registry sweep; vendor-published entry on
# registry.modelcontextprotocol.io with a DNS-verified namespace). Scopes
# omitted: the client requests the AS's advertised default, which keeps
# offline_access intact for token refresh.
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
  url: "https://api.val.town/v3/mcp"

env: []
---

# Val Town MCP Server

Val Town's official hosted MCP server. Create and run Val Town vals, manage projects and scheduled functions.

## How authentication works

1. Click **Connect account** on the Val Town card.
2. A Val Town sign-in window opens. Approve access.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

If the connection shows **Reconnect**, the grant expired or was revoked on the
vendor's side; run the connect flow again.

## Notes

- Tools are served by the vendor and discovered at session start.
