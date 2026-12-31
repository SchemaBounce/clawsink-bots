#!/usr/bin/env python3
"""Generate catalog/mcp-identity.json from the tools/** manifests.

The artifact is the machine-readable view of each server's identity,
ownership, sharing and isolation metadata, so core-api and the frontend read
one file instead of switching on provider names (dec-033). It also carries the
fallback every consumer must apply to a server that declares nothing.

Catalog metadata is not authorization (dec-377).

Usage:
  scripts/generate-mcp-identity-catalog.py           # write catalog/mcp-identity.json
  scripts/generate-mcp-identity-catalog.py --check   # fail if the file is stale
"""
import json
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mcp_identity  # noqa: E402

REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools")
OUT = os.path.join(REPO, "catalog", "mcp-identity.json")


def load(dirpath):
    js = os.path.join(dirpath, "server.json")
    md = os.path.join(dirpath, "SERVER.md")
    if os.path.isfile(js):
        with open(js, encoding="utf-8") as fh:
            return json.load(fh)
    if os.path.isfile(md):
        with open(md, encoding="utf-8", newline="") as fh:
            text = fh.read().replace("\r\n", "\n")
        end = text.find("\n---\n", 3)
        if not text.startswith("---") or end < 0:
            raise SystemExit(f"{os.path.basename(dirpath)}: SERVER.md has malformed frontmatter")
        return yaml.safe_load(text[3:end])
    return None


def build():
    servers = {}
    for name in sorted(os.listdir(TOOLS)):
        path = os.path.join(TOOLS, name)
        if not os.path.isdir(path):
            continue
        fm = load(path)
        if fm is None:
            raise SystemExit(f"{name}: no SERVER.md or server.json")
        errs = mcp_identity.validate_identity(fm, require=True)
        if errs:
            raise SystemExit(f"{name}: " + "; ".join(errs))
        entry = {k: fm[k] for k in mcp_identity.IDENTITY_FIELDS if k in fm}
        servers[name] = entry
    return {
        "schemaVersion": mcp_identity.IDENTITY_SCHEMA_VERSION,
        "notAuthorization": "Catalog metadata describes what a server allows. It never grants access to a connection.",
        "fallback": mcp_identity.FALLBACK,
        "servers": servers,
    }


def main():
    text = json.dumps(build(), indent=2, sort_keys=False) + "\n"
    if "--check" in sys.argv:
        try:
            with open(OUT, encoding="utf-8") as fh:
                current = fh.read()
        except FileNotFoundError:
            current = None
        if current != text:
            print("catalog/mcp-identity.json is stale: run scripts/generate-mcp-identity-catalog.py", file=sys.stderr)
            return 1
        print("catalog/mcp-identity.json is up to date")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {os.path.relpath(OUT, REPO)} ({len(json.loads(text)['servers'])} servers)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
