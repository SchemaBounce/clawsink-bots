---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: prometheus
  displayName: "Prometheus"
  version: "1.0.0"
  description: "Prometheus metrics, PromQL queries, alerts, and targets"
  tags: ["prometheus", "metrics", "promql", "monitoring"]
  category: "observability"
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
isolationMode: dedicated_gateway
transport:
  type: "stdio"
  command: "npx"
  # prometheus-mcp is a subcommand CLI: with no subcommand it prints its usage
  # and exits 1, so the gateway handshake died with child_exited on every
  # start. Verified against prometheus-mcp@1.1.3 itself: `stdio` is the only
  # subcommand that serves MCP over stdin/stdout (`http` serves Streamable
  # HTTP instead).
  args: ["-y", "prometheus-mcp@1.1.3", "stdio"]
env:
  - name: PROMETHEUS_URL
    description: "Prometheus server URL e.g. http://localhost:9090"
    required: true
# Prometheus exposes /-/healthy (HTTP 200 "Prometheus Server is Healthy.") with
# no auth requirement. Used as a pure reachability probe — Prometheus has no
# API token credential to validate so there is no validation: block.
healthProbe:
  request:
    method: GET
    url: "{PROMETHEUS_URL}/-/healthy"
  expect:
    status: 200
  on_status:
    "default": { state: failed }
  timeout_ms: 3000
  interval_seconds: 120
tools:
  - name: query_instant
    description: "PromQL instant query"
    category: queries
  - name: query_range
    description: "PromQL range query"
    category: queries
  - name: list_targets
    description: "List scrape targets"
    category: targets
  - name: list_alerts
    description: "List active alerts"
    category: alerts
  - name: list_rules
    description: "List alerting and recording rules"
    category: alerts
  - name: get_metadata
    description: "Get metric metadata"
    category: metadata
  - name: list_label_values
    description: "List values for a label"
    category: metadata
---

# Prometheus MCP Server

Provides direct Prometheus API access for bots that need to run PromQL queries, inspect scrape targets, and check alerting rules.

## Which Bots Use This

- **sre-devops** -- PromQL queries for incident investigation, target health checks, and alert rule inspection
- **data-analyst** -- Time-series metric analysis and trend detection via range queries

## Setup

1. Ensure your Prometheus instance is accessible from the workspace network
2. Add `PROMETHEUS_URL` in the MCP connection setup (e.g. `http://prometheus.monitoring:9090`)
3. The server starts automatically when a bot that references it runs

> `PROMETHEUS_URL` lives on the MCP connection and is injected by the gateway when a tool runs. The agent is granted the server's tools, not the raw value. There is nothing else to store.

## Team Usage

Add to your TEAM.md to share a single Prometheus server instance across monitoring bots:

```yaml
mcpServers:
  - ref: "tools/prometheus"
    reason: "Bots need Prometheus access for metric queries and alert inspection"
    config:
      default_step: "15s"
```
