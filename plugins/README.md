# Plugins

Plugins are OpenCLAW runtime extensions installed via npm. This directory does NOT contain plugin source code — it provides setup guides and recommended configurations for plugins commonly used by ClawSink bots.

## Installation

```bash
openclaw plugins install <npm-package-name>
```

## Commonly Used Plugins

| Plugin | Slot | Install | What It Does |
|--------|------|---------|-------------|
| `composio` | oauth | `openclaw plugins install @composio/openclaw-plugin@0.0.12` | Managed OAuth for 860+ apps (Gmail, Slack, GitHub, Notion, etc.) |
| `memory-lancedb` | memory | `openclaw plugins install @openclaw/memory-lancedb@2026.12.18` | Vector memory with auto-recall — replaces default memory |
| `microsoft-teams` | channel | `openclaw plugins install @openclaw/msteams@2026.12.18` | Teams channel with thread awareness and mention support |
| `voice-call` | channel | `openclaw plugins install @openclaw/voice-call@2026.12.18` | Telephony via Twilio — outbound calls and multi-turn voice |
| `n8n-workflow` | — | `openclaw plugins install n8n-workflow` | Create, trigger, and monitor n8n workflows from agents |
| `memos-cloud` | memory | `openclaw plugins install memos-cloud` | Cross-agent memory with async recall/save and configurable limits |
| `wacli` | channel | `openclaw plugins install wacli` | WhatsApp integration — message contacts, search history |

A manifest `ref` is the npm package at one exact version, such as `@openclaw/msteams@2026.12.18`. `@latest`, version ranges and bare names fail validation. Google Workspace is a skill built into the runtime, not a versioned plugin: bots connect Google through `tools/google-calendar` and `tools/google-drive`.

## Plugin Slots

Slots are exclusive — only one plugin per slot loads at a time:

- **memory**: `memory-lancedb` OR `memos-cloud` (not both)
- **channel**: `microsoft-teams` OR `voice-call` OR `wacli` (one per channel type)
- **oauth**: `composio` (currently the only OAuth manager)

Configure the active memory slot:
```
plugins.slots.memory = "memory-lancedb"
```

## Relationship to Bots and Teams

Plugins are declared in BOT.md under `plugins:` or in TEMPLATE.md under `plugins:` (team-level shared plugins). See [bots/README.md](../bots/README.md) for the full plugin field reference (categories, slots, config merging, field rules). See [templates/README.md](../teams/README.md) for how teams share plugins across all member bots.

When you install a bot pack, check its `plugins:` section to see what needs to be installed. Bots with `required: true` (the default) won't start without their plugins.

## Configuration

Plugin-specific configuration goes in your workspace settings, NOT in bot manifests. Bot manifests only declare *what* plugins are needed and *why* — secrets and environment-specific config live in the workspace.
