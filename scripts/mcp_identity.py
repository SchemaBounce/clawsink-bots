"""MCP catalog identity metadata: contract, fallback and validation.

Shared by tests/tools/validate-manifest.sh and
scripts/generate-mcp-identity-catalog.py so the two cannot disagree.

Catalog metadata describes what a server allows. It is never authorization:
access comes only from persisted connection ownership and grants (dec-033,
dec-377). A declaration can restrict choices. It cannot grant access.
"""

IDENTITY_SCHEMA_VERSION = 1

IDENTITY_CLASSES = ("credentialless", "user_account", "service_account", "organization_account")
OWNER_TYPES = ("user", "domain", "workspace", "agent")
CARDINALITIES = ("none", "one_per_owner", "multiple_per_owner")
ISOLATION_MODES = ("shared_pool", "dedicated_gateway")
GUIDANCE_KEYS = ("setup", "serviceIdentity")
GUIDANCE_MAX = 500

IDENTITY_FIELDS = (
    "identityClass",
    "defaultOwnerType",
    "supportedOwnerTypes",
    "credentialCardinality",
    "supportsDelegatedSharing",
    "isolationMode",
    "identityGuidance",
)

# Least permissive behavior. A consumer MUST apply this to any server that
# declares no identity metadata (unknown, community or bring-your-own), and to
# a manifest whose identitySchemaVersion it does not understand.
FALLBACK = {
    "identityClass": "user_account",
    "defaultOwnerType": "user",
    "supportedOwnerTypes": ["user"],
    "credentialCardinality": "one_per_owner",
    "supportsDelegatedSharing": False,
    "isolationMode": "dedicated_gateway",
}

SHARING_OWNERS = {"user", "domain", "workspace"}  # an agent owner cannot grant access


def has_credentials(fm):
    """True when the manifest declares auth or any sensitive env variable."""
    auth = fm.get("auth")
    if isinstance(auth, dict):
        kind = auth.get("type") or auth.get("method")
        if kind and kind != "none":
            return True
        if isinstance(auth.get("injection"), dict) and auth["injection"]:
            return True
    for e in fm.get("env") or []:
        if isinstance(e, dict) and e.get("sensitive"):
            return True
    return False


def validate_identity(fm, require=True):
    """Return a list of error strings for the identity block of a parsed manifest."""
    errors = []
    present = [k for k in IDENTITY_FIELDS if k in fm]
    if "identitySchemaVersion" in fm or present:
        if fm.get("identitySchemaVersion") != IDENTITY_SCHEMA_VERSION or isinstance(
            fm.get("identitySchemaVersion"), bool
        ):
            errors.append(f"identitySchemaVersion must be {IDENTITY_SCHEMA_VERSION}")
    elif require:
        errors.append("identity metadata is missing (identitySchemaVersion and identity fields)")
        return errors
    else:
        return errors

    for field in ("identityClass", "defaultOwnerType", "supportedOwnerTypes",
                  "credentialCardinality", "supportsDelegatedSharing", "isolationMode"):
        if field not in fm:
            errors.append(f"{field} is required when identity metadata is declared")
    if errors:
        return errors

    cls = fm["identityClass"]
    default = fm["defaultOwnerType"]
    owners = fm["supportedOwnerTypes"]
    card = fm["credentialCardinality"]
    sharing = fm["supportsDelegatedSharing"]
    iso = fm["isolationMode"]

    if cls not in IDENTITY_CLASSES:
        errors.append(f"identityClass {cls!r} is not one of: {', '.join(IDENTITY_CLASSES)}")
    if default not in OWNER_TYPES:
        errors.append(f"defaultOwnerType {default!r} is not one of: {', '.join(OWNER_TYPES)}")
    if card not in CARDINALITIES:
        errors.append(f"credentialCardinality {card!r} is not one of: {', '.join(CARDINALITIES)}")
    if iso not in ISOLATION_MODES:
        errors.append(f"isolationMode {iso!r} is not one of: {', '.join(ISOLATION_MODES)}")
    if not isinstance(sharing, bool):
        errors.append("supportsDelegatedSharing must be a boolean")

    owners_ok = isinstance(owners, list) and owners and all(isinstance(o, str) for o in owners)
    if not owners_ok:
        errors.append("supportedOwnerTypes must be a non-empty list of owner types")
    else:
        bad = [o for o in owners if o not in OWNER_TYPES]
        if bad:
            errors.append(f"supportedOwnerTypes has unknown owner type(s) {bad}")
        if len(set(owners)) != len(owners):
            errors.append("supportedOwnerTypes has duplicates")
        if default in OWNER_TYPES and default not in owners:
            errors.append("defaultOwnerType must be one of supportedOwnerTypes")

    guidance = fm.get("identityGuidance")
    if guidance is not None:
        if not isinstance(guidance, dict):
            errors.append("identityGuidance must be a mapping")
        else:
            for k, v in guidance.items():
                if k not in GUIDANCE_KEYS:
                    errors.append(f"identityGuidance.{k} is not one of: {', '.join(GUIDANCE_KEYS)}")
                elif not isinstance(v, str) or not v.strip() or len(v) > GUIDANCE_MAX:
                    errors.append(f"identityGuidance.{k} must be a non-empty string up to {GUIDANCE_MAX} characters")

    if errors or cls not in IDENTITY_CLASSES or not owners_ok:
        return errors

    # Contradictory combinations.
    creds = has_credentials(fm)
    if cls == "credentialless":
        if creds:
            errors.append("identityClass credentialless contradicts the declared auth or sensitive env")
        if card != "none":
            errors.append("identityClass credentialless requires credentialCardinality none")
        if sharing:
            errors.append("identityClass credentialless has no credential to share: supportsDelegatedSharing must be false")
    else:
        if not creds:
            errors.append(f"identityClass {cls} requires a declared auth or sensitive env; declare credentialless instead")
        if card == "none":
            errors.append(f"identityClass {cls} requires credentialCardinality one_per_owner or multiple_per_owner")
    if cls == "user_account":
        extra = [o for o in owners if o in ("domain", "workspace")]
        if extra:
            errors.append(
                f"identityClass user_account cannot allow owner type(s) {extra}: "
                "shared owners need a service_account or organization_account declaration (dec-377)"
            )
    if sharing and not (set(owners) & SHARING_OWNERS):
        errors.append("supportsDelegatedSharing is true but no supported owner type can grant access (agent-only owners)")
    return errors
