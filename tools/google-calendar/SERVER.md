---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-calendar
  displayName: "Google Calendar"
  version: "1.1.0"
  description: "Google Calendar events, scheduling, and meeting management"
  tags: ["google", "calendar", "scheduling", "meetings"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLECALENDAR"
  setupReason: "Authorized via Composio against your Google Calendar account. The agent calls execute_composio_tool with GOOGLECALENDAR_* action names (e.g. GOOGLECALENDAR_LIST_CALENDARS, GOOGLECALENDAR_EVENTS_LIST, GOOGLECALENDAR_CREATE_EVENT)."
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
  # Remote streamable-HTTP. The scoped, per-connected-account Composio MCP URL
  # is resolved automatically at connection time and stored on the
  # connection's transport_config, where the gateway reads it. There is no
  # local command; sessions connect by URL.
  type: "streamable-http"
env:
  # Optional. Leave blank to use your connected account.
  - name: COMPOSIO_API_KEY
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Google Calendar account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_calendars
    description: "List calendars"
    category: calendars
  - name: list_events
    description: "List events in a calendar"
    category: events
  - name: create_event
    description: "Create a calendar event"
    category: events
  - name: update_event
    description: "Update an existing event"
    category: events
  - name: delete_event
    description: "Delete an event"
    category: events
  - name: find_free_time
    description: "Find free/busy times"
    category: scheduling
  - name: quick_add
    description: "Quick-add event from text"
    category: events
  - name: move_event
    description: "Move event to another calendar"
    category: events
---

# Google Calendar MCP Server

Provides Google Calendar API tools for bots that manage events, scheduling, and meeting coordination.

## Auth Model: Composio (GOOGLECALENDAR)

This server is backed by the Composio GOOGLECALENDAR toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GOOGLECALENDAR_*` action names. The friendly tools above map to these toolkit actions: `list_calendars` -> `GOOGLECALENDAR_LIST_CALENDARS`; `list_events` -> `GOOGLECALENDAR_EVENTS_LIST`; `create_event` -> `GOOGLECALENDAR_CREATE_EVENT`; `update_event` -> `GOOGLECALENDAR_UPDATE_EVENT`; `delete_event` -> `GOOGLECALENDAR_DELETE_EVENT`; `find_free_time` -> `GOOGLECALENDAR_FIND_FREE_SLOTS`; `quick_add` -> `GOOGLECALENDAR_QUICK_ADD`; `move_event` -> `GOOGLECALENDAR_EVENTS_MOVE`.

## External Requirements

- A **Google Calendar account**, connected in Composio under the Google Calendar toolkit.

## Which Bots Use This

- **churn-predictor** -- Schedules check-in calls with at-risk customers
- **executive-assistant** -- Manages calendars, books meetings, and resolves scheduling conflicts
- **sales-pipeline** -- Schedules demos and follow-up meetings with prospects

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Google Calendar account under the GOOGLECALENDAR toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Google Calendar server instance across bots:

```yaml
mcpServers:
  - ref: "tools/google-calendar"
    reason: "Bots need calendar access for scheduling meetings and check-ins"
    config:
      default_calendar: "primary"
```
