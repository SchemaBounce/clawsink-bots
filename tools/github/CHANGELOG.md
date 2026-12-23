# github changelog

## 1.0.0

Changes made while the version stayed at 1.0.0, recorded here so they can be found:

- `GITHUB_PERSONAL_ACCESS_TOKEN` is optional. Left blank on a workspace or domain connection, the workspace's SchemaBounce GitHub App installation supplies the token (dec-074).
- Write tools carry author rules, and tools the manifest does not list are refused for a person's token (dec-335).

Full history: `git log -- tools/github`.
