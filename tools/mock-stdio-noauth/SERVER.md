---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: mock-stdio-noauth
  displayName: "Mock (stdio, no auth)"
  version: "1.0.0"
  description: "Local test MCP: stdio transport, no credentials (public). Validates the no-auth board/validate/use path."
  tags: ["mock", "test", "stdio", "public"]
  category: "testing"
  author: "schemabounce"
  license: "MIT"
# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: credentialless
defaultOwnerType: user
supportedOwnerTypes: [user, domain, workspace, agent]
credentialCardinality: none
supportsDelegatedSharing: false
isolationMode: shared_pool
transport:
  type: "stdio"
  command: "sb-mock-mcp"
  args: ["-name=mock-stdio-noauth"]
# No env, no auth block: public server.
validation:
  tool:
    name: mock_ping
    args: {}
  timeout_ms: 5000
tools:
  - name: mock_ping
    description: "Returns server identity."
    category: "read"
  - name: mock_echo
    description: "Echoes the message argument."
    category: "read"
  - name: mock_any
    description: "Accepts an arbitrary JSON value (any-typed arg, schema-repaired)."
    category: "read"
---

`sb-mock-mcp` test fixture (stdio, public). See `tools/MOCK_FIXTURES.md`.

