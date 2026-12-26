---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: basecamp
  displayName: "Basecamp"
  version: "1.1.0"
  description: "Basecamp project management, projects, todos, messages, and schedules"
  tags: ["basecamp", "project-management", "collaboration", "todos"]
  category: "project-issue"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "BASECAMP"
  setupReason: "Authorized via Composio against your Basecamp account. The agent calls execute_composio_tool with BASECAMP_* action names (e.g. BASECAMP_GET_PROJECTS, BASECAMP_GET_PROJECT, BASECAMP_LIST_TODOLISTS)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Basecamp account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_projects
    description: "List all projects in the account"
    category: projects
  - name: get_project
    description: "Get details of a specific project"
    category: projects
  - name: list_todolists
    description: "List to-do lists in a project"
    category: todos
  - name: create_todo
    description: "Create a new to-do item"
    category: todos
  - name: list_messages
    description: "List messages in a project message board"
    category: messages
  - name: post_message
    description: "Post a message to a project message board"
    category: messages
  - name: list_events
    description: "List events on a project schedule"
    category: schedules
  - name: list_people
    description: "List people in the account or project"
    category: projects
---

# Basecamp MCP Server

Provides Basecamp API tools for bots that manage projects, to-do lists, messages, and schedules.

## Auth Model: Composio (BASECAMP)

This server is backed by the Composio BASECAMP toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `BASECAMP_*` action names. The friendly tools above map to these toolkit actions: `list_projects` -> `BASECAMP_GET_PROJECTS`; `get_project` -> `BASECAMP_GET_PROJECT`; `list_todolists` -> `BASECAMP_LIST_TODOLISTS`; `create_todo` -> `BASECAMP_CREATE_TODO`; `list_messages` -> `BASECAMP_GET_BUCKETS_MESSAGE_BOARDS_MESSAGES`; `post_message` -> `BASECAMP_POST_BUCKETS_MESSAGE_BOARDS_MESSAGES`; `list_events` -> `BASECAMP_GET_BUCKETS_RECORDINGS_EVENTS`; `list_people` -> `BASECAMP_GET_PEOPLE`.

## External Requirements

- A **Basecamp account**, connected in Composio under the Basecamp toolkit.

## Which Bots Use This

- **project-manager** -- Manages projects, assigns to-dos, and tracks progress
- **executive-assistant** -- Posts messages and monitors project schedules

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Basecamp account under the BASECAMP toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Basecamp server instance across bots:

```yaml
mcpServers:
  - ref: "tools/basecamp"
    reason: "Bots need Basecamp access for project management and team collaboration"
    config:
      default_project: "Main Project"
```
