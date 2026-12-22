---
apiVersion: clawsink.schemabounce.com/v1
kind: McpServer
metadata:
  name: spotify
  displayName: "Spotify"
  version: "1.0.0"
  description: "Spotify Web API, tracks, playlists, artists, and playback"
  tags: ["spotify", "music", "audio", "streaming"]
  category: "social-media"
  author: "schemabounce"
  license: "MIT"
auth:
  method: "composio"
  composioToolkit: "SPOTIFY"
  setupReason: "Authorized via Composio's managed-OAuth gateway. The agent reaches this service through composio.execute_composio_tool with action names like SPOTIFY_*."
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
  type: "stdio"
  command: "npx"
  args: ["-y", "spotify-mcp@0.1.4"]
env:
  # Optional. Leave blank to use your connected account.
  - name: SPOTIFY_CLIENT_ID
    description: "Spotify app client ID"
    required: false
  - name: SPOTIFY_CLIENT_SECRET
    description: "Spotify app client secret"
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

## Which Bots Use This

- **content-strategist** -- Curates playlists for brand campaigns and content themes
- **data-analyst** -- Analyzes listening trends and audience engagement metrics

## Setup

1. Create a Spotify app in the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Copy the Client ID and Client Secret
3. Add `SPOTIFY_CLIENT_ID` and `SPOTIFY_CLIENT_SECRET` in the MCP connection setup
4. The server starts automatically when a bot that references it runs

## Team Usage

Add to your TEAM.md to share a single Spotify server instance across bots:

```yaml
mcpServers:
  - ref: "tools/spotify"
    reason: "Bots need Spotify access for playlist curation and music analytics"
    config:
      default_market: "US"
```
