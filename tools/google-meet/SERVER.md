---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: google-meet
  displayName: "Google Meet"
  version: "1.1.0"
  description: "Google Meet video conferencing, create meetings and manage participants"
  tags: ["google", "meet", "video", "conferencing"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "GOOGLEMEET"
  setupReason: "Authorized via Composio against your Google Meet account. The agent calls execute_composio_tool with GOOGLEMEET_* action names (e.g. GOOGLEMEET_CREATE_MEET, GOOGLEMEET_GET_MEET, GOOGLEMEET_LIST_CONFERENCE_RECORDS)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Google Meet account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: create_meeting
    description: "Create a Meet video conference"
    category: meetings
  - name: get_meeting_link
    description: "Get Meet link for an event"
    category: meetings
  - name: list_upcoming_meetings
    description: "List upcoming meetings with Meet links"
    category: conferencing
---

# Google Meet MCP Server

Provides Google Meet tools for bots that create and manage video conferences.

## Auth Model: Composio (GOOGLEMEET)

This server is backed by the Composio GOOGLEMEET toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `GOOGLEMEET_*` action names. The friendly tools above map to these toolkit actions: `create_meeting` -> `GOOGLEMEET_CREATE_MEET`; `get_meeting_link` -> `GOOGLEMEET_GET_MEET`; `list_upcoming_meetings` -> `GOOGLEMEET_LIST_CONFERENCE_RECORDS`.

## External Requirements

- A **Google Meet account**, connected in Composio under the Google Meet toolkit.

## Which Bots Use This

- **churn-predictor** -- Schedules video calls with at-risk customers for retention conversations
- **sales-pipeline** -- Creates demo meeting links and sends them to prospects
- **executive-assistant** -- Sets up team meetings and all-hands with video conferencing

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Google Meet account under the GOOGLEMEET toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Google Meet server instance across bots:

```yaml
mcpServers:
  - ref: "tools/google-meet"
    reason: "Bots need video conferencing for customer calls and team meetings"
```
