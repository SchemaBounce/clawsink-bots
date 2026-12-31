#!/usr/bin/env python3
"""Version and CHANGELOG rules for tools/<name>/SERVER.md.

Always: a server past 1.0.0 has tools/<name>/CHANGELOG.md, and the first
"## " heading of any CHANGELOG is the manifest's metadata.version.

With --base REF: a manifest that differs from REF has a higher version than it
has there. New servers are exempt. Together the two rules mean every manifest
change ships with a version bump and a changelog entry.

Usage: check-manifest-versions.py [--base REF] [--root DIR]
"""
import argparse
import pathlib
import re
import subprocess
import sys

VERSION = re.compile(r'^metadata:[ \t]*\n(?:[ \t]+.*\n|\n)*?  version:[ \t]*"?(\d+\.\d+\.\d+)"?[ \t]*$', re.M)
HEADING = re.compile(r"^## +\[?v?(\d+\.\d+\.\d+)", re.M)


def version_of(text):
    match = VERSION.search(text.replace("\r\n", "\n"))
    return match.group(1) if match else None


def key(version):
    return tuple(int(part) for part in version.split("."))


def base_text(root, ref, path):
    """The file at ref, or None when it does not exist there."""
    listed = subprocess.run(["git", "-C", str(root), "ls-tree", "--name-only", ref, "--", path],
                            check=True, capture_output=True, text=True).stdout.strip()
    if not listed:
        return None
    return subprocess.run(["git", "-C", str(root), "show", f"{ref}:{path}"],
                          check=True, capture_output=True).stdout.decode("utf-8")


def check(root, base=None):
    errors = []
    for manifest in sorted(root.glob("tools/*/SERVER.md")):
        name = manifest.parent.name
        text = manifest.read_bytes().decode("utf-8")
        version = version_of(text)
        if version is None:
            errors.append(f"{name}: metadata.version is missing or not MAJOR.MINOR.PATCH")
            continue
        changelog = manifest.parent / "CHANGELOG.md"
        if changelog.exists():
            top = HEADING.search(changelog.read_text(encoding="utf-8"))
            if not top or top.group(1) != version:
                errors.append(f"{name}: first CHANGELOG.md heading must be '## {version}'")
        elif version != "1.0.0":
            errors.append(f"{name}: version {version} needs a CHANGELOG.md")
        if base:
            before = base_text(root, base, f"tools/{name}/SERVER.md")
            if before is None or before.replace("\r\n", "\n") == text.replace("\r\n", "\n"):
                continue
            old = version_of(before)
            if old and key(version) <= key(old):
                errors.append(f"{name}: SERVER.md changed, so raise metadata.version above {old} "
                              "and add a CHANGELOG.md entry")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="git ref to compare manifests with")
    parser.add_argument("--root", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    errors = check(args.root, args.base)
    for error in errors:
        print(f"FAIL {error}")
    if not errors:
        print("PASS MCP server versions and changelogs")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
