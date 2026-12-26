---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: globalping
  displayName: "Globalping"
  version: "1.0.0"
  description: "Globalping's official hosted MCP server. Run network measurements (ping, traceroute, DNS, HTTP) from probes worldwide."
  tags: ["network", "ping", "traceroute", "diagnostics", "monitoring"]
  category: "developer-tools"
  author: "jsdelivr"
  license: "Proprietary"

# MCP-spec OAuth 2.1 (RFC 9728 challenge + RFC 8414 discovery + RFC 7591 DCR),
# the same generic flow as freee and notion-remote. There is NO pasted
# credential: the platform runs the consent flow against the vendor's own
# authorization server and keeps the access token fresh. The env spec is empty
# on purpose; a declared var would render a credential form no one can fill.
auth:
  type: oauth2_mcp
  scopes: ["measurements"]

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
  url: "https://mcp.globalping.dev/mcp"

env: []
---

# Globalping MCP Server

Globalping's official hosted MCP server. Run network measurements (ping, traceroute, DNS, HTTP) from probes worldwide.

## How authentication works

1. Click **Connect account** on the Globalping card.
2. A Globalping sign-in window opens. Approve access for the workspace.
3. The platform stores the OAuth grant and keeps the access token fresh. Agents
   never see the token; it is injected at session start.

No API key exists for this server. If the connection shows **Reconnect**, the
grant expired or was revoked on the vendor's side; run the connect flow again.

## Notes

- Requested scopes are pinned to measurements.
- Tools are served by the vendor and discovered at session start (ping, traceroute, DNS, MTR, and HTTP measurements).
- Requested scope: measurements.
