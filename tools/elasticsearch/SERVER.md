---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: elasticsearch
  displayName: "Elasticsearch"
  version: "1.0.0"
  description: "Elasticsearch search and analytics, queries, indices, and aggregations"
  tags: ["elasticsearch", "search", "analytics", "logging"]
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
  args: ["-y", "@elastic/mcp-server-elasticsearch@0.3.1"]
env:
  - name: ELASTICSEARCH_URL
    description: "Elasticsearch cluster URL e.g. https://localhost:9200"
    required: true
    sensitive: true
  - name: ELASTICSEARCH_API_KEY
    description: "Elasticsearch API key"
    required: false
    sensitive: true
tools:
  - name: search
    description: "Search documents"
    category: search
  - name: get_document
    description: "Get document by ID"
    category: documents
  - name: index_document
    description: "Index a document"
    category: documents
  - name: list_indices
    description: "List indices"
    category: indices
  - name: get_mapping
    description: "Get index mapping"
    category: indices
  - name: aggregate
    description: "Run aggregation"
    category: search
  - name: get_cluster_health
    description: "Cluster health"
    category: cluster
---

# Elasticsearch MCP Server

Provides Elasticsearch tools for bots that need full-text search, log analysis, index management, and aggregation queries.

## Which Bots Use This

- **data-analyst** — Search queries, aggregations, and index exploration
- **sre-devops** — Log analysis, cluster health monitoring, and index management

## Setup

1. Ensure your Elasticsearch cluster is accessible from the workspace network
2. Add `ELASTICSEARCH_URL` in the MCP connection setup
3. Optionally add `ELASTICSEARCH_API_KEY` for authenticated clusters
4. The server starts automatically when a bot that references it runs

## Team Usage

Add to your TEAM.md to share a single Elasticsearch server instance across bots:

```yaml
mcpServers:
  - ref: "tools/elasticsearch"
    reason: "Bots need Elasticsearch access for search, log analysis, and monitoring"
    config:
      default_index: "logs-*"
```
