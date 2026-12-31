---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: microsoft-teams
  displayName: "Microsoft Teams"
  version: "1.1.0"
  description: "Microsoft Teams, messages, channels, and meetings"
  tags: ["microsoft", "teams", "chat", "meetings", "enterprise"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "MICROSOFT_TEAMS"
  setupReason: "Authorized via Composio against your Microsoft Teams account. The agent calls execute_composio_tool with MICROSOFT_TEAMS_* action names (e.g. MICROSOFT_TEAMS_TEAMS_POST_CHANNEL_MESSAGE, MICROSOFT_TEAMS_TEAMS_LIST_CHANNELS, MICROSOFT_TEAMS_TEAMS_LIST)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Microsoft Teams account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: send_message
    description: "Send a message to a Teams channel or chat"
    category: messages
  - name: list_channels
    description: "List channels in a team"
    category: channels
  - name: list_teams
    description: "List teams the app has access to"
    category: teams
  - name: create_channel
    description: "Create a new channel in a team"
    category: channels
  - name: list_messages
    description: "List messages in a channel"
    category: messages
  - name: schedule_meeting
    description: "Schedule a Teams meeting"
    category: meetings
  - name: list_members
    description: "List members of a team or channel"
    category: teams
---

# Microsoft Teams MCP Server

Provides Microsoft Teams tools for enterprise messaging, channel management, and meeting scheduling via the Microsoft Graph API.

## Auth Model: Composio (MICROSOFT_TEAMS)

This server is backed by the Composio MICROSOFT_TEAMS toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `MICROSOFT_TEAMS_*` action names. The friendly tools above map to these toolkit actions: `send_message` -> `MICROSOFT_TEAMS_TEAMS_POST_CHANNEL_MESSAGE`; `list_channels` -> `MICROSOFT_TEAMS_TEAMS_LIST_CHANNELS`; `list_teams` -> `MICROSOFT_TEAMS_TEAMS_LIST`; `create_channel` -> `MICROSOFT_TEAMS_TEAMS_CREATE_CHANNEL`; `list_messages` -> `MICROSOFT_TEAMS_TEAMS_LIST_CHANNEL_MESSAGES`; `schedule_meeting` -> `MICROSOFT_TEAMS_CREATE_MEETING`; `list_members` -> `MICROSOFT_TEAMS_LIST_TEAM_MEMBERS`.

## External Requirements

- A **Microsoft Teams account**, connected in Composio under the Microsoft Teams toolkit.

## Which Bots Use This

- **executive-assistant** -- Schedules meetings, sends reminders, manages team communications
- **customer-support** -- Handles internal escalation channels and cross-team coordination
- **hr-assistant** -- Posts company announcements, manages onboarding channels
- **incident-commander** -- Creates war-room channels and coordinates incident response

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Microsoft Teams account under the MICROSOFT_TEAMS toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Teams server instance across bots:

```yaml
mcpServers:
  - ref: "tools/microsoft-teams"
    reason: "Enterprise bots need Teams access for internal communication and meetings"
    config:
      default_team_id: "your-team-id"
```
