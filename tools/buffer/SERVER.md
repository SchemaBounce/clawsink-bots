---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: buffer
  displayName: "Buffer"
  version: "1.0.0"
  description: "Buffer's official hosted MCP server. Draft, schedule, and analyze social posts across connected channels with your Buffer account."
  tags: ["buffer", "scheduling", "social-media", "publishing"]
  category: "social-media"
  author: "buffer"
  license: "Proprietary"

# MCP-spec OAuth 2.1 (RFC 9728 challenge + RFC 8414 discovery + RFC 7591 DCR),
# live-probed 2026-07-16 (social content sweep). AS auth.buffer.com, DCR at /reg; advertised scopes cover posts/ideas/account/insights/engagements + offline_access.
# Scopes omitted: the client requests the AS's advertised default, which
# keeps offline_access intact for token refresh where the vendor offers it.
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
  url: "https://mcp.buffer.com/mcp"

env: []
---

# Buffer MCP Server

Buffer's official hosted MCP server. Draft, schedule, and analyze social posts across connected channels.

## How authentication works

1. Click **Connect account** on the Buffer card.
2. A Buffer sign-in window opens. Approve access.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

If the connection shows **Reconnect**, the grant expired or was revoked on the
vendor's side; run the connect flow again.

## Notes

- Publishing tools post to connected social accounts; the platform's publish-class approval rules apply to those agent actions.
- Tools are served by the vendor and discovered at session start.
