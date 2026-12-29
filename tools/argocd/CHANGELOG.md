# argocd changelog

## 1.0.1

- 2026-12-26 db10e0c fix(argocd): name the token ARGOCD_API_TOKEN, the variable argocd-mcp reads

Existing connections keep the old `ARGOCD_AUTH_TOKEN` key. Re-enter the token under `ARGOCD_API_TOKEN`.

## 1.0.0

Baseline for this changelog:

- 2026-07-12 19aab7c checkpoint: SERVER.md catalog sweep across 65 tool manifests + MCP tooling handoff doc
- 2026-04-06 2073ea8 feat: add argocd, schemabounce, and kolumn as first-class MCP servers
