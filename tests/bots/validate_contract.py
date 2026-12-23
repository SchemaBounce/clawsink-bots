#!/usr/bin/env python3
"""Check bot manifests and data seeds against the shapes core-api decodes.

core-api reads BOT.md / TEMPLATE.md with yaml.v3 into typed structs and the
data-seeds files with encoding/json. A wrong shape there does not stop
activation: the seed is skipped or decodes to nothing, so only a check here
notices. The shapes mirror schemabounce-api/internal/clawsink/types.go
(SkillManifest, Zone1Seeds, Zone3Seeds), seedBotEntitySchemas and
CreateEntitySchemaRequest.Validate. Change them together.

Usage: validate_contract.py [repo-root]
"""
import json
import pathlib
import sys

import yaml

FIELD_TYPES = {"string", "number", "boolean", "array", "object", "date"}

# A dict is a mapping with those typed keys (other keys are ignored), a
# one-item list is a sequence of that shape, str is any scalar.
STRINGS = [str]
REFS = [{"ref": str}]
MANIFEST = {
    "metadata": {"name": str, "version": str, "description": str, "tags": STRINGS},
    "agent": {"capabilities": STRINGS, "instructions": str, "toolInstructions": str},
    "model": {"provider": str, "preferred": str, "maxTokenBudget": int, "maxTurns": int},
    "schedule": {"default": str, "tasks": [{}]},
    "messaging": {"listensTo": [{}], "sendsTo": [{}]},
    "data": {"entityTypesRead": STRINGS, "entityTypesWrite": STRINGS, "memoryNamespaces": STRINGS},
    "zones": {"zone1Read": STRINGS, "zone2Domains": STRINGS},
    "skills": REFS,
    "rules": REFS,
    "plugins": REFS,
    "toolPacks": REFS,
    "mcpServers": REFS,
    "setup": {"steps": [{"id": str, "type": str, "minCount": int}]},
    "goals": [{}],
}


class UniqueKeyLoader(yaml.SafeLoader):
    """yaml.v3 rejects a repeated mapping key; PyYAML keeps the last one."""


def _mapping(loader, node):
    keys = [k.value for k, _ in node.value if k.tag != "tag:yaml.org,2002:merge"]
    repeated = sorted({k for k in keys if isinstance(k, str) and keys.count(k) > 1})
    if repeated:
        raise yaml.YAMLError(f"repeated key(s) {repeated} at line {node.start_mark.line + 2}")
    return loader.construct_mapping(node)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def check_shape(value, shape, where, errors):
    if value is None:
        return
    if isinstance(shape, dict):
        if not isinstance(value, dict):
            errors.append(f"{where}: must be a mapping")
            return
        for key, sub in shape.items():
            check_shape(value.get(key), sub, f"{where}.{key}" if where else key, errors)
    elif isinstance(shape, list):
        if not isinstance(value, list):
            errors.append(f"{where}: must be a list")
            return
        for i, item in enumerate(value):
            check_shape(item, shape[0], f"{where}[{i}]", errors)
    elif shape is int:
        if type(value) is not int:
            errors.append(f"{where}: must be a whole number")
    elif isinstance(value, (dict, list)):
        errors.append(f"{where}: must be a single value")


def frontmatter(path, errors):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---" or "---" not in (l.strip() for l in lines[1:]):
        errors.append("no YAML frontmatter")
        return None
    end = next(i for i, l in enumerate(lines[1:], 1) if l.strip() == "---")
    try:
        doc = yaml.load("\n".join(lines[1:end]), Loader=UniqueKeyLoader)
    except yaml.YAMLError as e:
        errors.append(f"frontmatter is not valid YAML: {' '.join(str(e).split())}")
        return None
    if not isinstance(doc, dict):
        errors.append("frontmatter is not a mapping")
        return None
    return doc


def check_bot(root, path, errors):
    doc = frontmatter(path, errors)
    if doc is None:
        return
    before = len(errors)
    check_shape(doc, MANIFEST, "", errors)
    if len(errors) > before:
        return
    for i, ref in enumerate(doc.get("mcpServers") or []):
        name = str(ref.get("ref", ""))
        if not name.startswith("tools/") or not (root / name / "SERVER.md").is_file():
            errors.append(f"mcpServers[{i}]: '{name}' has no tools/<name>/SERVER.md")
    for direction, key in (("sendsTo", "to"), ("listensTo", "from")):
        for i, entry in enumerate((doc.get("messaging") or {}).get(direction) or []):
            targets = entry.get(key)
            for bot in targets if isinstance(targets, list) else [targets]:
                if bot not in (None, "*") and not (root / "bots" / str(bot) / "BOT.md").is_file():
                    errors.append(f"messaging.{direction}[{i}]: no bot named '{bot}'")


def check_template(root, path, errors):
    doc = frontmatter(path, errors)
    if doc is None:
        return
    for section, kind, filename in (("bots", "bots", "BOT.md"), ("dataKits", "data-kits", "KIT.md")):
        entries = doc.get(section) or []
        if not isinstance(entries, list):
            errors.append(f"{section}: must be a list")
            continue
        for i, entry in enumerate(entries):
            ref = str(entry.get("ref", "")) if isinstance(entry, dict) else ""
            name = ref.split("@")[0]
            if not name.startswith(kind + "/") or not (root / name / filename).is_file():
                errors.append(f"{section}[{i}]: '{ref}' does not resolve to {kind}/<name>/{filename}")


def check_north_star(doc, errors):
    seeds = doc.get("seeds")
    if not isinstance(seeds, list):
        errors.append("needs a 'seeds' list")
        return
    for i, seed in enumerate(seeds):
        if not isinstance(seed, dict) or not isinstance(seed.get("key"), str) or not seed["key"]:
            errors.append(f"seeds[{i}]: needs a non-empty string 'key'")
        elif "value" not in seed:
            errors.append(f"seeds[{i}] ({seed['key']}): needs a 'value'")


def check_entity_types(doc, errors):
    types = doc.get("entityTypes")
    if not isinstance(types, list):
        errors.append("needs an 'entityTypes' list")
        return
    for i, et in enumerate(types):
        name = et.get("name") if isinstance(et, dict) else None
        if not isinstance(name, str) or not 0 < len(name) <= 100:
            errors.append(f"entityTypes[{i}]: needs a 'name' of 1 to 100 characters")
            continue
        fields, sample = et.get("fields"), et.get("sampleFields")
        if sample is not None and not (isinstance(sample, list) and all(isinstance(f, str) for f in sample)):
            errors.append(f"{name}: 'sampleFields' must be a list of field names")
        if fields is not None:
            if not isinstance(fields, dict) or not fields:
                errors.append(f"{name}: 'fields' must map each name to a definition (a list of names is 'sampleFields')")
                continue
            for field, spec in fields.items():
                kind = spec.get("type") if isinstance(spec, dict) else None
                if kind not in FIELD_TYPES:
                    errors.append(f"{name}.{field}: type {kind!r} is not one of {sorted(FIELD_TYPES)}")
        elif not sample:
            errors.append(f"{name}: needs 'fields' or 'sampleFields', or no schema is seeded")


def check_memory(doc, errors):
    memories = doc.get("memories")
    if not isinstance(memories, list):
        errors.append("needs a 'memories' list")
        return
    for i, mem in enumerate(memories):
        if not isinstance(mem, dict) or not all(
            isinstance(mem.get(k), str) and mem[k] for k in ("namespace", "key")
        ) or not isinstance(mem.get("value"), str):
            errors.append(f"memories[{i}]: needs string 'namespace', 'key' and 'value'")


SEEDS = {
    "zone1-north-star.json": check_north_star,
    "zone2-entity-types.json": check_entity_types,
    "zone3-initial-memory.json": check_memory,
}


def validate(root):
    """Return (files checked, ["path: problem", ...])."""
    failures, checked = [], 0
    paths = [(p, check_bot) for p in root.glob("bots/*/BOT.md")]
    paths += [(p, check_template) for p in root.glob("templates/*/TEMPLATE.md")]
    for path, check in sorted(paths):
        errors = []
        check(root, path, errors)
        checked += 1
        failures += [f"{path.relative_to(root).as_posix()}: {e}" for e in errors]
    patterns = ("bots/*/data-seeds/*.json", "packs/*/data-seeds/*.json",
                "data-kits/**/*.json", "shared/**/*.json", "catalog/**/*.json")
    for path in sorted({p for pattern in patterns for p in root.glob(pattern)}):
        errors = []
        checked += 1
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, UnicodeError) as e:
            errors.append(f"not valid JSON: {e}")
        else:
            check = SEEDS.get(path.name) if path.parent.name == "data-seeds" else None
            if check:
                if isinstance(doc, dict):
                    check(doc, errors)
                else:
                    errors.append("top level must be an object")
        failures += [f"{path.relative_to(root).as_posix()}: {e}" for e in errors]
    return checked, failures


def main(argv):
    root = pathlib.Path(argv[1] if len(argv) > 1 else pathlib.Path(__file__).parents[2]).resolve()
    checked, failures = validate(root)
    for failure in failures:
        print(f"  FAIL {failure}")
    print(f"Results: {checked} files checked, {len(failures)} failures")
    return 1 if failures or not checked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
