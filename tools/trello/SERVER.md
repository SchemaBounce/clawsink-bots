---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: trello
  displayName: "Trello"
  version: "1.1.0"
  description: "Trello boards, cards, lists, boards, and checklists"
  tags: ["trello", "kanban", "project-management", "boards"]
  category: "project-issue"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "TRELLO"
  setupReason: "Authorized via Composio against your Trello account. The agent calls execute_composio_tool with TRELLO_* action names (e.g. TRELLO_GET_MEMBERS_BOARDS_BY_ID_MEMBER, TRELLO_GET_BOARDS_BY_ID_BOARD, TRELLO_GET_BOARDS_CARDS_BY_ID_BOARD)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Trello account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: list_boards
    description: "List all boards for the authenticated user"
    category: boards
  - name: get_board
    description: "Get details of a specific board"
    category: boards
  - name: list_cards
    description: "List cards on a board or in a list"
    category: cards
  - name: create_card
    description: "Create a new card on a list"
    category: cards
  - name: update_card
    description: "Update an existing card"
    category: cards
  - name: move_card
    description: "Move a card to a different list or board"
    category: cards
  - name: list_lists
    description: "List all lists on a board"
    category: lists
  - name: add_checklist
    description: "Add a checklist to a card"
    category: checklists
---

# Trello MCP Server

Provides Trello API tools for bots that manage kanban boards, cards, lists, and checklists.

## Auth Model: Composio (TRELLO)

This server is backed by the Composio TRELLO toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `TRELLO_*` action names. The friendly tools above map to these toolkit actions: `list_boards` -> `TRELLO_GET_MEMBERS_BOARDS_BY_ID_MEMBER`; `get_board` -> `TRELLO_GET_BOARDS_BY_ID_BOARD`; `list_cards` -> `TRELLO_GET_BOARDS_CARDS_BY_ID_BOARD`; `create_card` -> `TRELLO_ADD_CARDS`; `update_card` -> `TRELLO_UPDATE_CARDS_BY_ID_CARD`; `move_card` -> `TRELLO_UPDATE_CARDS_BY_ID_CARD`; `list_lists` -> `TRELLO_GET_BOARDS_LISTS_BY_ID_BOARD`; `add_checklist` -> `TRELLO_ADD_CARDS_CHECKLISTS_BY_ID_CARD`.

## External Requirements

- A **Trello account**, connected in Composio under the Trello toolkit.

## Which Bots Use This

- **project-manager** -- Tracks tasks across kanban boards, moves cards through stages
- **executive-assistant** -- Creates and organizes cards for action items from meetings

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Trello account under the TRELLO toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Trello server instance across bots:

```yaml
mcpServers:
  - ref: "tools/trello"
    reason: "Bots need Trello access for task tracking and kanban board management"
    config:
      default_board: "Sprint Board"
```
