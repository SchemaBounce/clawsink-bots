#!/usr/bin/env python3
"""Generate index.json: every marketplace manifest in one file.

The marketplace backend used to fetch each BOT.md / TEMPLATE.md / PACK.md /
SERVER.md / RULE.md / KIT.md with its own GitHub Contents API call, which exhausts the token rate
limit on a cold cache. With this file it reads one path instead.

The file has no timestamp, so the output is deterministic and --check can
compare it byte for byte. The commit that last touched it is the version.

Usage:
  scripts/generate-manifest-index.py           # write index.json
  scripts/generate-manifest-index.py --check   # fail if index.json is stale
"""
import json
import os
import sys

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "index.json")
SCHEMA_VERSION = 1

# section -> (directory, manifest file name)
SECTIONS = {
    "bots": ("bots", "BOT.md"),
    "domainTemplates": ("templates", "TEMPLATE.md"),
    "packs": ("packs", "PACK.md"),
    "tools": ("tools", "SERVER.md"),
    "rules": ("rules", "RULE.md"),
    "dataKits": ("data-kits", "KIT.md"),
}


def frontmatter(path):
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read().replace("\r\n", "\n")
    if not text.endswith("\n"):
        text += "\n"
    end = text.find("\n---\n", 3)
    if not text.startswith("---") or end < 0:
        raise SystemExit(f"{os.path.relpath(path, REPO)}: malformed frontmatter")
    rel = os.path.relpath(path, REPO)
    try:
        data = yaml.safe_load(text[3:end])
    except yaml.YAMLError as exc:
        raise SystemExit(f"{rel}: invalid YAML frontmatter: {exc}")
    if not isinstance(data, dict):
        raise SystemExit(f"{rel}: frontmatter is not a mapping")
    return data


def build():
    index = {"schemaVersion": SCHEMA_VERSION}
    for section, (directory, filename) in SECTIONS.items():
        entries = {}
        root = os.path.join(REPO, directory)
        for name in sorted(os.listdir(root)):
            path = os.path.join(root, name, filename)
            if os.path.isfile(path):
                entries[name] = frontmatter(path)
        index[section] = entries
    return index


def main():
    text = json.dumps(build(), indent=2, sort_keys=False, default=str) + "\n"
    if "--check" in sys.argv:
        try:
            with open(OUT, encoding="utf-8") as fh:
                current = fh.read()
        except FileNotFoundError:
            current = None
        if current != text:
            print("index.json is stale: run scripts/generate-manifest-index.py", file=sys.stderr)
            return 1
        print("index.json is up to date")
        return 0
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    counts = {k: len(v) for k, v in json.loads(text).items() if isinstance(v, dict)}
    print(f"wrote index.json {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
