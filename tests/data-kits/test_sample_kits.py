#!/usr/bin/env python3
"""SAMPLE_KITS.md must match templates/*/TEMPLATE.md and data-kits/*/sample-data.json."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
errors = []

def err(msg):
    errors.append(msg)

# --- parse the table ---------------------------------------------------------
rows = {}
doc = ROOT / "SAMPLE_KITS.md"
if not doc.is_file():
    print("FAIL: SAMPLE_KITS.md is missing")
    sys.exit(1)
for line in doc.read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|\s*(own kit|fallback)\s*\|\s*(.+?)\s*\|$", line)
    if m:
        tmpl, kit, source, ents = m.groups()
        if tmpl in rows:
            err(f"duplicate row for template {tmpl}")
        rows[tmpl] = (kit, source, ents)

templates = sorted(p.parent.name for p in (ROOT / "templates").glob("*/TEMPLATE.md"))
for t in templates:
    if t not in rows:
        err(f"template {t} has no row in SAMPLE_KITS.md")
for t in rows:
    if t not in templates:
        err(f"SAMPLE_KITS.md names template {t}, which does not exist")

def counts(kit):
    f = ROOT / "data-kits" / kit / "sample-data.json"
    if not f.is_file():
        err(f"kit {kit}: {f.relative_to(ROOT)} is missing")
        return None
    rec = json.loads(f.read_text(encoding="utf-8")).get("records")
    if not isinstance(rec, dict) or not rec:
        err(f"kit {kit}: sample-data.json has no records")
        return None
    return {k: len(v) for k, v in rec.items()}

for t, (kit, source, ents) in rows.items():
    bundled = re.findall(r'ref:\s*"data-kits/([^@"]+)@', (ROOT / "templates" / t / "TEMPLATE.md").read_text(encoding="utf-8")) if t in templates else []
    if source == "own kit":
        if bundled != [kit]:
            err(f"{t}: table says own kit {kit}, TEMPLATE.md bundles {bundled}")
        got = counts(kit)
        if got is not None:
            want = ", ".join(f"{k} ({n})" for k, n in got.items())
            if ents != want:
                err(f"{t}: entity list drifted.\n    table: {ents}\n    file:  {want}")
    else:
        if bundled:
            err(f"{t}: marked fallback but TEMPLATE.md bundles {bundled}")
        if not (ROOT / "data-kits" / kit / "sample-data.json").is_file():
            err(f"{t}: fallback kit {kit} does not exist")
        if ents != f"same as `{kit}`":
            err(f"{t}: fallback entity cell must read: same as `{kit}`")

for d in sorted((ROOT / "data-kits").iterdir()):
    if d.is_dir() and not any(k == d.name for k, src, _ in rows.values() if src == "own kit"):
        err(f"kit {d.name} is not the own kit of any template in SAMPLE_KITS.md")

if errors:
    print("FAIL: SAMPLE_KITS.md is out of step:")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print(f"OK: {len(rows)} templates, all sample kits match SAMPLE_KITS.md")
