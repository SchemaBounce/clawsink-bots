#!/usr/bin/env python3
"""Write catalog/llm-catalog-snapshot.json from the platform's LLM catalog.

The bot manifest validator reads provider and alias NAMES from this file, so the
repository keeps no hand-written list of either. Alias targets are deliberately
left out: the platform owns them (dec-104).

Usage: python3 scripts/generate-llm-catalog-snapshot.py
"""

import json
import pathlib
import urllib.request

URL = "https://api.schemabounce.com/api/v1/llm/catalog"
OUT = pathlib.Path(__file__).resolve().parent.parent / "catalog" / "llm-catalog-snapshot.json"


def main() -> None:
    request = urllib.request.Request(URL, headers={"User-Agent": "clawsink-catalog-snapshot"})
    with urllib.request.urlopen(request, timeout=30) as response:
        catalog = json.load(response)
    snapshot = {
        "generatedBy": "scripts/generate-llm-catalog-snapshot.py",
        "source": URL,
        "chatProviders": sorted(p["id"] for p in catalog["chatProviders"]),
        "aliases": sorted(catalog["aliases"]),
    }
    if not snapshot["chatProviders"] or not snapshot["aliases"]:
        raise SystemExit("catalog returned no providers or aliases; snapshot left unchanged")
    OUT.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
