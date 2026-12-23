---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: twilio
  displayName: "Twilio"
  version: "1.1.0"
  description: "Twilio communications. SMS, voice calls, and messaging"
  tags: ["twilio", "sms", "voice", "messaging", "communications"]
  category: "communication"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "TWILIO"
  setupReason: "Authorized via Composio against your Twilio account. The agent calls execute_composio_tool with TWILIO_* action names (e.g. TWILIO_CREATE_MESSAGE, TWILIO_LIST_MESSAGE, TWILIO_FETCH_MESSAGE)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Twilio account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: send_sms
    description: "Send an SMS message"
    category: sms
  - name: list_messages
    description: "List SMS messages"
    category: sms
  - name: get_message
    description: "Get details of a specific message"
    category: sms
  - name: make_call
    description: "Initiate a voice call"
    category: voice
  - name: list_calls
    description: "List voice calls"
    category: voice
  - name: get_call
    description: "Get details of a specific call"
    category: voice
  - name: list_phone_numbers
    description: "List phone numbers on the account"
    category: numbers
---

# Twilio MCP Server

Provides Twilio communications tools for SMS, voice calls, and phone number management. An alternative to agentphone for bots that need direct Twilio API access.

## Auth Model: Composio (TWILIO)

This server is backed by the Composio TWILIO toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `TWILIO_*` action names. The friendly tools above map to these toolkit actions: `send_sms` -> `TWILIO_CREATE_MESSAGE`; `list_messages` -> `TWILIO_LIST_MESSAGE`; `get_message` -> `TWILIO_FETCH_MESSAGE`; `make_call` -> `TWILIO_CREATE_CALL`; `list_calls` -> `TWILIO_LIST_CALL`; `get_call` -> `TWILIO_FETCH_CALL`; `list_phone_numbers` -> `TWILIO_LIST_INCOMING_PHONE_NUMBER`.

## External Requirements

- A **Twilio account**, connected in Composio under the Twilio toolkit.

## Which Bots Use This

- **customer-support** -- Sends SMS notifications and follow-ups to customers
- **sales-pipeline** -- Sends outreach SMS and initiates demo call scheduling
- **executive-assistant** -- Sends reminders and notifications via SMS
- **incident-commander** -- Sends SMS alerts during incidents

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Twilio account under the TWILIO toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Twilio server instance across bots:

```yaml
mcpServers:
  - ref: "tools/twilio"
    reason: "Bots need SMS and voice capabilities for customer communication"
    config:
      default_from_number: "+1234567890"
```
