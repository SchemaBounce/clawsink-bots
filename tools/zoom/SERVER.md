---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: zoom
  displayName: "Zoom"
  version: "1.1.0"
  description: "Zoom video conferencing, meetings, webinars, and recordings"
  tags: ["zoom", "video", "conferencing", "meetings", "webinars"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "ZOOM"
  setupReason: "Authorized via Composio against your Zoom account. The agent calls execute_composio_tool with ZOOM_* action names (e.g. ZOOM_CREATE_A_MEETING, ZOOM_LIST_MEETINGS, ZOOM_GET_A_MEETING)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Zoom account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: create_meeting
    description: "Create a new Zoom meeting"
    category: meetings
  - name: list_meetings
    description: "List scheduled meetings"
    category: meetings
  - name: get_meeting
    description: "Get details of a specific meeting"
    category: meetings
  - name: update_meeting
    description: "Update an existing meeting"
    category: meetings
  - name: delete_meeting
    description: "Delete a scheduled meeting"
    category: meetings
  - name: list_recordings
    description: "List cloud recordings"
    category: recordings
  - name: list_participants
    description: "List participants of a meeting"
    category: participants
---

# Zoom MCP Server

Provides Zoom tools for meeting management, recording access, and participant tracking via the Zoom Server-to-Server OAuth API.

## Auth Model: Composio (ZOOM)

This server is backed by the Composio ZOOM toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `ZOOM_*` action names. The friendly tools above map to these toolkit actions: `create_meeting` -> `ZOOM_CREATE_A_MEETING`; `list_meetings` -> `ZOOM_LIST_MEETINGS`; `get_meeting` -> `ZOOM_GET_A_MEETING`; `update_meeting` -> `ZOOM_UPDATE_A_MEETING`; `delete_meeting` -> `ZOOM_DELETE_A_MEETING`; `list_recordings` -> `ZOOM_LIST_ALL_RECORDINGS`; `list_participants` -> `ZOOM_GET_PAST_MEETING_PARTICIPANTS`.

## External Requirements

- A **Zoom account**, connected in Composio under the Zoom toolkit.

## Which Bots Use This

- **sales-pipeline** -- Schedules and tracks demo calls with prospects
- **executive-assistant** -- Creates and manages meeting schedules
- **customer-success** -- Schedules onboarding and check-in calls
- **hr-assistant** -- Coordinates interview scheduling

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Zoom account under the ZOOM toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Zoom server instance across bots:

```yaml
mcpServers:
  - ref: "tools/zoom"
    reason: "Bots need Zoom access for scheduling and managing video meetings"
    config:
      default_timezone: "America/New_York"
```
