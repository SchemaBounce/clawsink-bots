# Scripts

Helpers for authoring and validating the content in this repo.

## `validate-team-manifests.py`

Validates every `templates/*/TEMPLATE.md` manifest against the org-chart schema
documented in [`../teams/README.md`](../teams/README.md).

Checks applied to every team:

- `orgChart.roles[*].bot` must appear in `bots[*].ref` (or the legacy bare
  `- NAME` form).
- `orgChart.roles[*].reportsTo` must be `null` or appear in `bots[*]`.

Checks applied only when a team opts into nested domains by declaring
`orgChart.domains[]` (unmigrated teams stay green on this block):

- Every `head:` value (recursive through `children`) must be empty or
  reference a bot in `bots[]`.
- Every `name:` value must be unique across the domain tree.

### Running

```bash
python3 scripts/validate-team-manifests.py
```

Exits `0` and prints `OK — N team(s) validated` on success; exits `1` and
prints `FAIL: …` lines on the first violations.

No external dependencies — Python 3 stdlib only.

## `create-bot.sh`

Existing scaffolder for authoring new bot directories. See its `--help`.

## `probe-remote-mcp.sh` / `remote-mcp-candidates.txt`

Reusable harness for finding and verifying official, hosted, OAuth-based
remote MCP servers before authoring a new `oauth2_mcp` `SERVER.md` entry.
See [`README-remote-mcp-sweep.md`](README-remote-mcp-sweep.md).

## `generate-manifest-index.py`

Writes `index.json` at the repo root: the frontmatter of every `BOT.md`,
`TEMPLATE.md`, `PACK.md`, `SERVER.md`, `RULE.md` and `KIT.md` in one file,
under `bots`, `domainTemplates`, `packs`, `tools`, `rules` and `dataKits`. A consumer such as the
marketplace backend reads this one path instead of making one GitHub Contents
API call per manifest, which avoids the rate limit on a cold cache. The file
has no timestamp, so `--check` can compare it byte for byte.

Run `python3 scripts/generate-manifest-index.py` after you change any of
those manifests and commit the result. `hooks/pre-commit` does this for you
when it is installed. `tests/validate-all.sh`, CI on pull requests and CI on
pushes to `development` and `main` fail if `index.json` is stale.
