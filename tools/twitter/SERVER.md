---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: twitter
  displayName: "Twitter / X"
  version: "2.1.0"
  description: "Twitter/X API via Composio. Post and delete tweets, reply, look up a tweet, search recent and full-archive conversations, and read user profiles for the X account you sign in with."
  tags: ["twitter", "x", "social", "marketing", "composio"]
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "TWITTER"
  setupReason: "Sign in with your X account through Composio. No X developer app is needed on your side. The agent calls execute_composio_tool with TWITTER_* action names (e.g. TWITTER_CREATION_OF_A_POST, TWITTER_RECENT_SEARCH, TWITTER_GET_USER_BY_ID)."
  sign_in_verified: "2026-11-20"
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
    description: "Composio API key from composio.dev/settings. Only needed to use your own Composio project instead of signing in with your X account."
    required: false
    sensitive: true

tools:
  - name: create_post
    description: "Post a new tweet (publish action, gate behind approval)"
    category: tweets
  - name: reply
    description: "Reply to an existing tweet by setting the in-reply-to tweet id on a new post (publish action, gate behind approval)"
    category: tweets
  - name: delete_post
    description: "Delete a tweet by its post id"
    category: tweets
  - name: get_post
    description: "Look up a single tweet by its post id"
    category: tweets
  - name: search_recent
    description: "Search tweets from the last 7 days using X search syntax"
    category: search
  - name: search_full_archive
    description: "Search the full public tweet archive from March 2006 onward"
    category: search
  - name: get_user
    description: "Read a user's public profile by user id"
    category: users
---

# Twitter / X MCP Server

Provides Twitter/X tools via Composio for the X account you sign in with. Covers posting, replies, deletes, single-tweet lookup, recent and full-archive search, and user reads.

## Auth Model: Composio (TWITTER)

This server is backed by the Composio TWITTER toolkit (79 tools). Bots call `execute_composio_tool` with `TWITTER_*` action names. The friendly tools above are a curated subset that map to real toolkit actions:

| Friendly tool | Composio action |
|---------------|-----------------|
| create_post | TWITTER_CREATION_OF_A_POST |
| reply | TWITTER_CREATION_OF_A_POST (with the in-reply-to tweet id parameter) |
| delete_post | TWITTER_POST_DELETE_BY_POST_ID |
| get_post | TWITTER_POST_LOOKUP_BY_POST_ID |
| search_recent | TWITTER_RECENT_SEARCH |
| search_full_archive | TWITTER_FULL_ARCHIVE_SEARCH |
| get_user | TWITTER_GET_USER_BY_ID |

## Sign-In

Click Connect and sign in with the X account the agents should post as. Composio stopped offering a shared Twitter app in February 2026, so the sign-in runs through an X app SchemaBounce registered for this tool. You do not need an X Developer account.

## Posting Is Approval-Gated

`create_post` and `reply` publish publicly. Every publish is held behind explicit human approval in the workspace Inbox before it goes live. Deletes, lookups, search, and user reads are not gated.

## External Requirements

- An X account with permission to post for your brand.
- X rate limits apply to posting and search. Plan posting and search volume accordingly.

## Which Bots Use This

- **social-media-manager** -- Publishes approved tweets and replies after human approval, deletes when needed, and searches for context. Posting runs behind the approval gate.
- **social-media-monitor** -- Searches recent tweets for brand mentions and sentiment. Monitoring only, no posting.

## Setup

1. Open the Twitter / X tool in your workspace and click Connect.
2. Sign in with your X account and approve read and write access.
3. The server starts automatically when a bot that references it runs.

## Team Usage

```yaml
mcpServers:
  - ref: "tools/twitter"
    reason: "Social bots need Twitter/X access for approved posting and brand monitoring"
```
