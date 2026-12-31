---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: heygen
  displayName: "HeyGen"
  version: "1.0.0"
  description: "HeyGen's official hosted MCP server. Generate avatar videos, manage video projects, and retrieve renders with your HeyGen account."
  tags: ["heygen", "avatar", "video-generation", "ai-video"]
  category: "ai"
  author: "heygen"
  license: "Proprietary"

# MCP-spec OAuth 2.1 (RFC 9728 challenge + RFC 8414 discovery + RFC 7591 DCR),
# live-probed 2026-07-16 (social content sweep). AS api2.heygen.com, DCR at /v1/oauth/register; official per developers.heygen.com/mcp.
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
  url: "https://mcp.heygen.com/mcp"

env: []
---

# HeyGen MCP Server

HeyGen's official hosted MCP server. Generate avatar videos, manage video projects, and retrieve renders.

## How authentication works

1. Click **Connect account** on the HeyGen card.
2. A HeyGen sign-in window opens. Approve access.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

If the connection shows **Reconnect**, the grant expired or was revoked on the
vendor's side; run the connect flow again.

## Notes

- Publishing tools post to connected social accounts; the platform's publish-class approval rules apply to those agent actions.
- Tools are served by the vendor and discovered at session start.
