# Contributing to ClawSink Bots

## Adding a Bot

1. Create `bots/{bot-name}/` directory (kebab-case)
2. Create `BOT.md` with YAML frontmatter -- see [bots/README.md](bots/README.md) for the full format
3. Create `SOUL.md` -- agent identity, under 800 tokens
4. Create `data-seeds/` with `zone1-north-star.json`, `zone2-entity-types.json`, `zone3-initial-memory.json`
5. Do not create an `agents/` directory: the runtime does not load bot-local sub-agents (see [bots/README.md](bots/README.md))

**Canonical example**: `bots/blog-writer/` (full SOUL.md and data seeds)

**Do not bump the version by hand.** When `hooks/pre-commit` and `hooks/post-commit` are installed (see the README), a commit that touches a bot raises its patch version and rewrites the domain template pins for it. A version you write yourself is bumped again, so `1.0.12` becomes `1.0.14` instead of `1.0.13`. Edit the content, commit, and read the version the hook wrote. Without the hooks installed, bump the version and the template pins by hand.

## Adding a Team

1. Create `templates/{team-name}/` directory (kebab-case)
2. Create `TEMPLATE.md` with YAML frontmatter including `orgChart` -- see [templates/README.md](templates/README.md) for the full format
3. All bots referenced in `bots[].ref` must exist in the `bots/` directory
4. Every bot must appear in `orgChart.roles` with a role, reportsTo, and domain
5. Exactly one bot must have `role: lead` with `reportsTo: null`

**Canonical example**: `templates/sales-team/` (has orgChart, escalation paths, pinned bots)

## Adding a Skill

Do not add one here (dec-202). This repository authors no skills. Reference `skills/schemabounce` and, where a credible public skill exists, a `registry:<owner>/<repo>/<skill>` ref. Where none exists, put the instructions in the bot's own `SOUL.md` or `AGENTS.md`. See [skills/README.md](skills/README.md) and [docs/skills-to-public-registry.md](docs/skills-to-public-registry.md).

## Adding an MCP Server

1. Create `tools/{server-name}/` directory (kebab-case)
2. Create `SERVER.md` with YAML frontmatter -- see [tools/README.md](tools/README.md) for the full format
3. Define `transport` (stdio, sse, or streamable-http)
4. List required `env` variables (names only -- never include actual values)
5. List all `tools` the server provides with descriptions and categories
6. Reference from bots via `mcpServers[].ref: "tools/{server-name}"`
7. For team-wide servers, add to TEMPLATE.md `mcpServers` section

**Canonical example**: `tools/github/SERVER.md` (stdio transport, 25 tools across 3 categories)

**MCP Servers vs Plugins**: MCP servers provide external tool endpoints via the Model Context Protocol. Plugins are npm-based SchemaBounce runtime extensions (OAuth, memory, channels). Use MCP servers for external API access; use plugins for runtime capabilities.

## Validation Checklist

Before submitting a PR:

- [ ] `metadata.name` matches directory name in every manifest
- [ ] BOT.md has all required YAML fields (see spec)
- [ ] SOUL.md exists and is under 800 tokens
- [ ] data-seeds/ has all 3 JSON files with valid content
- [ ] TEMPLATE.md orgChart has exactly 1 lead with `reportsTo: null`
- [ ] Every bot in team appears exactly once in orgChart.roles
- [ ] Escalation paths only reference bots in the team
- [ ] No secrets, credentials, or API keys in any file
- [ ] No competitor names (Fivetran, Hevo, Airbyte, etc.)
- [ ] Plugin refs are an npm package at one exact version (no `@latest`, ranges or bare names)
- [ ] Models are `*_latest` aliases, never pinned ids
- [ ] No text calls any surface the only place to approve
- [ ] No dollar amounts -- use `estimatedCostTier` and `estimatedTokensPerRun`
- [ ] All `mcpServers[].ref` point to existing `tools/` directories
- [ ] SERVER.md has valid YAML with `kind: McpServer`
- [ ] No secrets in MCP server `env` -- names only, no values
- [ ] Markdown body after `---` provides marketplace documentation

## Manifest Parsing

All manifest files are parsed programmatically to populate the SchemaBounce marketplace. The YAML frontmatter is extracted and mapped directly to UI elements. See the "How the Marketplace Parser Works" section in [README.md](README.md) for the exact field-to-UI mapping.

Breaking the YAML format will break the marketplace. Validate before committing.

## File Format Rules

- YAML frontmatter must be delimited by `---` on its own line
- Markdown body follows after the closing `---`
- All YAML strings with special characters must be quoted
- Use kebab-case for names, snake_case for entity types, camelCase for YAML fields
- Maximum line length: none enforced, but keep YAML readable

## Declaring Authentication

A server's `auth` (or `env`) block declares WHAT a connection needs, never how
the platform wires it internally.

- **Customer-supplied credential** (API key, token): declare it in `env` with
  `name`, `description`, `required`, `sensitive`. The description should tell
  the customer where to create the key on the provider's site.
- **Sign in with the provider** (OAuth): declare `auth.type: oauth2_mcp`. If
  the provider supports standard OAuth discovery and dynamic client
  registration, that is all you declare. If it does not, the platform supplies
  a registered client; pin only the provider's public `authorization_endpoint`
  and `token_endpoint`.
- **Bridged from a connected account** (the customer already connected this
  provider elsewhere in their workspace): mark the env entry `required: false`
  and say in the description that a connected account covers it.

Never put platform wiring in a manifest: no secret storage locations, no
deployment or configuration flags, no internal source references, no
operator instructions. If a server needs platform-side setup, that lives in
the platform's private documentation, and this repo carries only the
customer-facing entry. This repo is public; see
`.claude/rules/public-repo-no-internal-content.md` for the full contract.
