---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: cal
  displayName: "Cal.com"
  version: "1.0.0"
  description: "Cal.com scheduling, bookings, availability, and event types"
  tags: ["cal", "scheduling", "calendar", "bookings"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
# Declarative auth + validation + healthProbe.
auth:
  type: http_bearer
  token_env: CAL_API_KEY

# Identity, ownership and sharing metadata (dec-033, dec-377). Describes what the
# catalog allows; it never grants access. Authorization comes only from persisted
# connection ownership and grants. See tools/README.md "Identity metadata".
identitySchemaVersion: 1
identityClass: user_account
defaultOwnerType: user
supportedOwnerTypes: [user, agent]
credentialCardinality: one_per_owner
supportsDelegatedSharing: false
isolationMode: shared_pool
transport:
  type: "stdio"
  command: "npx"
  args: ["-y", "cal-mcp@1.0.6"]
env:
  # Optional. Leave blank to use your connected account.
  - name: CAL_API_KEY
    description: "Cal.com API key from cal.com/settings/developer"
    required: false
    sensitive: true

# /v1/me returns the authenticated user. Idempotent, no cost.
validation:
  request:
    method: GET
    url: https://api.cal.com/v1/me
  expect:
    status: 200
  on_status:
    "401": { state: needs_setup, message: "Cal.com rejected the API key (401). Generate a new key at https://app.cal.com/settings/developer/api-keys and update CAL_API_KEY." }
    "403": { state: needs_setup, message: "API key lacks required permissions (403)." }
    "default": { state: failed }
  timeout_ms: 5000

healthProbe:
  request:
    method: GET
    url: https://api.cal.com/v1/me
  expect:
    status: 200
  on_status:
    "default": { state: failed }
  timeout_ms: 3000
  interval_seconds: 300

tools:
  - name: list_bookings
    description: "List upcoming and past bookings"
    category: bookings
  - name: create_booking
    description: "Create a new booking"
    category: bookings
  - name: cancel_booking
    description: "Cancel an existing booking"
    category: bookings
  - name: list_event_types
    description: "List available event types"
    category: events
  - name: get_availability
    description: "Get available time slots"
    category: availability
  - name: list_schedules
    description: "List configured schedules"
    category: availability
---

# Cal.com MCP Server

Provides Cal.com API tools for managing bookings, checking availability, and configuring event types.

## Which Bots Use This

- **executive-assistant** -- Books meetings, checks availability, and manages scheduling conflicts
- **sales-pipeline** -- Schedules product demos and follow-up calls with prospects

## Setup

1. Log in to [Cal.com](https://cal.com/) and navigate to Settings > Developer
2. Generate an API key
3. Add `CAL_API_KEY` in the MCP connection setup
4. The server starts automatically when a bot that references it runs

## Team Usage

Add to your TEAM.md to share a single Cal.com server instance across bots:

```yaml
mcpServers:
  - ref: "tools/cal"
    reason: "Bots need Cal.com access for scheduling meetings and managing availability"
    config:
      default_event_type: "30min"
```
