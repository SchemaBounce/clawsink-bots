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

# A dict is a mapping with those typed keys (other keys are ignored; {} is any
# mapping), a one-item list is a sequence of that shape, str is any scalar, and
# OrScalar is a mapping that the struct also accepts as a bare scalar.
class OrScalar(dict):
    pass


# GoalTemplateTargetDef.UnmarshalYAML decodes value as a float64, or a bool.
NUMBER = "number"
STRINGS = [str]
REFS = [{"ref": str, "inline": str}]
TOOL_PACKS = [{"ref": str, "reason": str}]
PLUGINS = [{"ref": str, "slot": str, "required": bool, "reason": str, "config": {}}]
MCP_SERVERS = [{"ref": str, "required": bool, "reason": str, "config": {}}]
REQUIREMENTS = {"minTier": str}
ENTITY_FILTER = OrScalar(entity=str, filter={})
GOAL = {
    "name": str, "description": str, "category": str, "feedback": {},
    "metric": {"type": str, "entity": str, "filter": {}, "source": str, "namespace": str,
               "numerator": ENTITY_FILTER, "denominator": ENTITY_FILTER,
               "measurement": str, "check": str},
    "target": OrScalar(operator=str, value=NUMBER, period=str, condition=str),
}
WORKFLOW_STEP = {
    "name": str, "description": str, "requiredTools": STRINGS, "maxTurns": int,
    "outputs": [{"entityType": str, "requiredFields": STRINGS}],
    "selfReview": bool, "reviewCriteria": STRINGS,
}
SETUP_STEP = {
    "id": str, "name": str, "description": str, "type": str, "group": str, "priority": str,
    "reason": str, "ref": str, "secretName": str, "entityType": str, "minCount": int,
    "target": {"namespace": str, "key": str}, "key": str, "ui": {},
}
MANIFEST = {
    "apiVersion": str,
    "kind": str,
    "metadata": {"name": str, "displayName": str, "version": str, "description": str,
                 "category": str, "tags": STRINGS, "author": str, "license": str},
    "agent": {"capabilities": STRINGS, "hostingMode": str, "defaultDomain": str,
              "instructions": str, "toolInstructions": str},
    "model": {"provider": str, "preferred": str, "fallback": str, "thinkLevel": str,
              "maxTokenBudget": int, "maxTurns": int},
    "cost": {"estimatedTokensPerRun": int, "estimatedCostTier": str},
    "schedule": {"default": str,
                 "recommendations": {"light": str, "standard": str, "intensive": str},
                 "tasks": [{"name": str, "cronExpression": str, "timezone": str, "prompt": str}]},
    "messaging": {"listensTo": [{}], "sendsTo": [{}]},
    "data": {"entityTypesRead": STRINGS, "entityTypesWrite": STRINGS, "memoryNamespaces": STRINGS},
    "zones": {"zone1Read": STRINGS, "zone2Domains": STRINGS},
    "skills": REFS,
    "rules": REFS,
    "plugins": PLUGINS,
    "toolPacks": TOOL_PACKS,
    "mcpServers": MCP_SERVERS,
    "requirements": REQUIREMENTS,
    "workflow": {"name": str, "version": str, "steps": [WORKFLOW_STEP]},
    "automations": {"triggers": [{"name": str, "entityType": str, "eventType": str,
                                  "targetAgent": str, "condition": str, "promptTemplate": str}]},
    "setup": {"steps": [SETUP_STEP]},
    "goals": [GOAL],
}
DOMAIN = {"name": str, "description": str, "head": str}
DOMAIN["children"] = [DOMAIN]
TEMPLATE = {
    "apiVersion": str,
    "kind": str,
    "metadata": {**MANIFEST["metadata"], "domain": str, "estimatedMonthlyCost": str},
    # a bot entry may also be a bare name, which check_shape lets through as OrScalar
    "bots": [OrScalar(ref=str, overrides={"name": str, "schedule": str},
                      skillSwaps={"remove": STRINGS, "add": STRINGS})],
    "skills": REFS,
    "rules": REFS,
    "plugins": PLUGINS,
    "toolPacks": TOOL_PACKS,
    "mcpServers": MCP_SERVERS,
    "dataKits": [{"ref": str, "required": bool, "installSampleData": bool}],
    "northStar": {},
    "orgChart": {
        "lead": str,
        "roles": [{"bot": str, "role": str, "reportsTo": str, "domain": str}],
        "escalation": {"critical": str, "unhandled": str,
                       "paths": [{"name": str, "trigger": str, "chain": STRINGS}]},
        "domains": [DOMAIN],
    },
    "requirements": REQUIREMENTS,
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
    if isinstance(shape, OrScalar) and not isinstance(value, (dict, list)):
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
    elif shape == NUMBER:
        if not isinstance(value, (int, float)):  # bool is an int here
            errors.append(f"{where}: must be a number, true or false")
    elif shape is bool:
        if type(value) is not bool:
            errors.append(f"{where}: must be true or false")
    elif shape is int:
        if type(value) is not int:
            errors.append(f"{where}: must be a whole number")
    elif isinstance(value, (dict, list)):
        errors.append(f"{where}: must be a single value")


def frontmatter(path, errors):
    lines = path.read_text(encoding="utf-8").split("\n")
    lines = [line.removesuffix("\r") for line in lines]
    end = next((i for i, line in enumerate(lines[1:], 1) if line == "---"), None)
    if not lines[0].startswith("---") or end is None:
        errors.append("no YAML frontmatter")
        return None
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
        name = str((ref or {}).get("ref", ""))
        if not name.startswith("tools/") or not (root / name / "SERVER.md").is_file():
            errors.append(f"mcpServers[{i}]: '{name}' has no tools/<name>/SERVER.md")
    for direction, key in (("sendsTo", "to"), ("listensTo", "from")):
        for i, entry in enumerate((doc.get("messaging") or {}).get(direction) or []):
            targets = (entry or {}).get(key)
            for bot in targets if isinstance(targets, list) else [targets]:
                if bot not in (None, "*") and not (root / "bots" / str(bot) / "BOT.md").is_file():
                    errors.append(f"messaging.{direction}[{i}]: no bot named '{bot}'")


def check_template(root, path, errors):
    doc = frontmatter(path, errors)
    if doc is None:
        return
    before = len(errors)
    check_shape(doc, TEMPLATE, "", errors)
    if len(errors) > before:
        return
    for section, kind, filename in (("bots", "bots", "BOT.md"), ("dataKits", "data-kits", "KIT.md")):
        entries = doc.get(section) or []
        if not isinstance(entries, list):
            errors.append(f"{section}: must be a list")
            continue
        for i, entry in enumerate(entries):
            # a bare string bot entry means bots/<name> (TemplateBotRef.UnmarshalYAML)
            if isinstance(entry, str) and section == "bots":
                ref = f"bots/{entry}"
            else:
                ref = str(entry.get("ref", "")) if isinstance(entry, dict) else ""
            name = ref.split("@")[0]
            if not name.startswith(kind + "/") or not (root / name / filename).is_file():
                errors.append(f"{section}[{i}]: '{ref}' does not resolve to {kind}/<name>/{filename}")


def check_strings(obj, keys, where, errors):
    """encoding/json fails the whole file when a string member holds another type."""
    for key in keys:
        if obj.get(key) is not None and not isinstance(obj[key], str):
            errors.append(f"{where}: '{key}' must be a string")


def check_field(spec, where, errors):
    if not isinstance(spec, dict) or spec.get("type") not in FIELD_TYPES:
        kind = spec.get("type") if isinstance(spec, dict) else None
        errors.append(f"{where}: type {kind!r} is not one of {sorted(FIELD_TYPES)}")
        return
    check_strings(spec, ("description",), where, errors)
    if spec.get("required") is not None and not isinstance(spec["required"], bool):
        errors.append(f"{where}: 'required' must be true or false")
    enum = spec.get("enum")
    if enum is not None and not (isinstance(enum, list) and all(isinstance(v, str) for v in enum)):
        errors.append(f"{where}: 'enum' must be a list of strings")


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
        else:
            check_strings(seed, ("description",), f"seeds[{i}]", errors)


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
        check_strings(et, ("displayName", "description", "domain"), name, errors)
        fields, sample = et.get("fields"), et.get("sampleFields")
        if sample is not None and not (isinstance(sample, list) and all(isinstance(f, str) for f in sample)):
            errors.append(f"{name}: 'sampleFields' must be a list of field names")
        if fields is not None:
            if not isinstance(fields, dict) or not fields:
                errors.append(f"{name}: 'fields' must map each name to a definition (a list of names is 'sampleFields')")
                continue
            for field, spec in fields.items():
                check_field(spec, f"{name}.{field}", errors)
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
