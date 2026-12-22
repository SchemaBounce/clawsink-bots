#!/usr/bin/env python3
"""Checks on the text this repository ships into customer workspaces.

1. Plugin refs name a package at one exact version (dec-086): no "@latest", no
   range, no bare name.
2. No text calls one surface the only place to approve (dec-045).
3. No competitor names (CONTRIBUTING.md, dec-018).

Usage: check-content.py [repo-root]
"""

import pathlib
import re
import sys

SHIPPED_DIRS = ("bots", "templates", "data-kits", "tools", "packs", "rules", "plugins", "catalog", "shared", "skills")
COMPETITORS = re.compile(r"(?<![a-z])(fivetran|airbyte|hevo|estuary|matillion|stitchdata|striim)(?![a-z])", re.I)
ONLY_SURFACE = re.compile(
    r"only approval (surface|channel|place)|no other approval (surface|channel)|inbox is the only", re.I
)
EXACT_REF = re.compile(r"(@[a-z0-9._-]+/)?[a-z0-9._-]+@\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?")
PLUGIN_REF = re.compile(r"\s*(?:-\s*)?ref:\s*[\"']?([^\"'\s#]+)")


def plugin_refs(text):
    """Yield (line number, ref) for each entry of every `plugins:` block."""
    inside = False
    for number, line in enumerate(text.splitlines(), 1):
        if re.match(r"plugins:\s*(#.*)?$", line):
            inside = True
            continue
        if inside and line and not line[0].isspace() and not line.startswith(("-", "#")):
            inside = False
        match = PLUGIN_REF.match(line) if inside else None
        # "ref: string" is the field reference in bots/README.md, not a value.
        if match and match.group(1) != "string":
            yield number, match.group(1)


def check(root):
    errors = []
    for directory in SHIPPED_DIRS:
        for path in sorted((root / directory).rglob("*")):
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            name = path.relative_to(root).as_posix()
            for number, line in enumerate(text.splitlines(), 1):
                if match := COMPETITORS.search(line):
                    errors.append(f"{name}:{number}: competitor name '{match.group(0)}'")
                if match := ONLY_SURFACE.search(line):
                    errors.append(f"{name}:{number}: '{match.group(0)}' (dec-045: one approval record, any surface)")
            if path.name in ("BOT.md", "TEMPLATE.md", "README.md"):
                for number, ref in plugin_refs(text):
                    if not EXACT_REF.fullmatch(ref):
                        errors.append(f"{name}:{number}: plugin ref '{ref}' is not pinned to one exact version")
    return errors


def main():
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
    errors = check(root)
    for error in errors:
        print(f"FAIL {error}")
    print(f"Content checks: {len(errors)} failure(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
