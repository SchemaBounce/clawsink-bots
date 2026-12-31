---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: spotify
  displayName: "Spotify"
  version: "1.1.0"
  description: "Spotify Web API, tracks, playlists, artists, and playback"
  tags: ["spotify", "music", "audio", "streaming"]
  category: "social-media"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "SPOTIFY"
  setupReason: "Authorized via Composio against your Spotify account. The agent calls execute_composio_tool with SPOTIFY_* action names (e.g. SPOTIFY_SEARCH_FOR_ITEM, SPOTIFY_GET_TRACK, SPOTIFY_GET_PLAYLIST)."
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
    description: "Composio API key from composio.dev/settings. Authenticates the Composio MCP gateway. Your Spotify account is then connected inside Composio."
    required: false
    sensitive: true
tools:
  - name: search_tracks
    description: "Search for tracks by query"
    category: tracks
  - name: get_track
    description: "Get details of a specific track"
    category: tracks
  - name: get_playlist
    description: "Get a playlist and its tracks"
    category: playlists
  - name: create_playlist
    description: "Create a new playlist"
    category: playlists
  - name: add_to_playlist
    description: "Add tracks to a playlist"
    category: playlists
  - name: get_artist
    description: "Get artist information and discography"
    category: artists
  - name: get_recommendations
    description: "Get track recommendations based on seeds"
    category: tracks
---

# Spotify MCP Server

Provides Spotify Web API tools for searching music, managing playlists, and retrieving artist and track data.

## Auth Model: Composio (SPOTIFY)

This server is backed by the Composio SPOTIFY toolkit. Authentication is managed by Composio. Bots call `execute_composio_tool` with `SPOTIFY_*` action names. The friendly tools above map to these toolkit actions: `search_tracks` -> `SPOTIFY_SEARCH_FOR_ITEM`; `get_track` -> `SPOTIFY_GET_TRACK`; `get_playlist` -> `SPOTIFY_GET_PLAYLIST`; `create_playlist` -> `SPOTIFY_CREATE_PLAYLIST`; `add_to_playlist` -> `SPOTIFY_ADD_ITEMS_TO_PLAYLIST`; `get_artist` -> `SPOTIFY_GET_ARTIST`; `get_recommendations` -> `SPOTIFY_GET_RECOMMENDATIONS`.

## External Requirements

- A **Spotify account**, connected in Composio under the Spotify toolkit.

## Which Bots Use This

- **content-strategist** -- Curates playlists for brand campaigns and content themes
- **data-analyst** -- Analyzes listening trends and audience engagement metrics

## Setup

1. Sign up at [composio.dev](https://composio.dev) and get your API key.
2. In Composio, connect your Spotify account under the SPOTIFY toolkit.
3. The server starts automatically when a bot that references it runs.

## Team Usage

Add to your TEAM.md to share a single Spotify server instance across bots:

```yaml
mcpServers:
  - ref: "tools/spotify"
    reason: "Bots need Spotify access for playlist curation and music analytics"
    config:
      default_market: "US"
```
