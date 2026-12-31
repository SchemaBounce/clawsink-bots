---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: postgres
  displayName: "PostgreSQL"
  version: "1.0.0"
  description: "PostgreSQL database, queries, schema inspection, and data exploration"
  tags: ["postgres", "postgresql", "database", "sql"]
  category: "databases"
  author: "schemabounce"
  license: "MIT"
# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: service_account
defaultOwnerType: user
supportedOwnerTypes: [user, domain, workspace, agent]
credentialCardinality: multiple_per_owner
supportsDelegatedSharing: true
isolationMode: dedicated_gateway
transport:
  type: "stdio"
  command: "npx"
  args: ["-y", "@modelcontextprotocol/server-postgres@0.6.2"]
env:
  - name: POSTGRES_CONNECTION_STRING
    description: "PostgreSQL connection string e.g. postgresql://user:pass@host:5432/db"
    required: true
    sensitive: true
tools:
  - name: query
    description: "Execute read-only SQL query"
    category: queries
  - name: list_tables
    description: "List all tables in the database"
    category: schema
  - name: describe_table
    description: "Get table schema and columns"
    category: schema
  - name: list_schemas
    description: "List database schemas"
    category: schema
---

# PostgreSQL MCP Server

Provides PostgreSQL database tools for bots that need to query data, inspect schemas, and explore database structures.

## Which Bots Use This

- **data-analyst** — Database exploration, ad-hoc queries, and schema inspection

## Setup

1. Prepare a PostgreSQL connection string with read-only credentials
2. Add `POSTGRES_CONNECTION_STRING` in the MCP connection setup
3. The server starts automatically when a bot that references it runs

**Note:** Read-only by default for safety. Use a dedicated read-only database user to prevent accidental writes.

## Team Usage

Add to your TEAM.md to share a single PostgreSQL server instance across bots:

```yaml
mcpServers:
  - ref: "tools/postgres"
    reason: "Bots need database access for analytics queries and schema inspection"
    config:
      default_schema: "public"
```
