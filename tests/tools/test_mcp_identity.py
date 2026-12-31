"""Unit tests for MCP catalog identity metadata validation (scripts/mcp_identity.py)."""
import copy
import os
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import mcp_identity as mi  # noqa: E402

BASE_USER = {
    "identitySchemaVersion": 1,
    "identityClass": "user_account",
    "defaultOwnerType": "user",
    "supportedOwnerTypes": ["user", "agent"],
    "credentialCardinality": "one_per_owner",
    "supportsDelegatedSharing": True,
    "isolationMode": "shared_pool",
    "auth": {"type": "oauth2_mcp"},
}
BASE_NONE = {
    "identitySchemaVersion": 1,
    "identityClass": "credentialless",
    "defaultOwnerType": "user",
    "supportedOwnerTypes": ["user", "workspace"],
    "credentialCardinality": "none",
    "supportsDelegatedSharing": False,
    "isolationMode": "shared_pool",
}


def variant(base, **kw):
    d = copy.deepcopy(base)
    for k, v in kw.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    return d


class IdentityValidation(unittest.TestCase):
    def errs(self, fm, require=True):
        return mi.validate_identity(fm, require=require)

    def assertRejects(self, fm, needle):
        errs = self.errs(fm)
        self.assertTrue(any(needle in e for e in errs), f"want {needle!r} in {errs}")

    def test_valid_user_and_credentialless(self):
        self.assertEqual(self.errs(BASE_USER), [])
        self.assertEqual(self.errs(BASE_NONE), [])

    def test_valid_service_account(self):
        fm = variant(BASE_USER, identityClass="service_account", supportedOwnerTypes=["user", "workspace"],
                     credentialCardinality="multiple_per_owner",
                     identityGuidance={"serviceIdentity": "Use a bot token."})
        self.assertEqual(self.errs(fm), [])

    def test_missing_metadata_required_in_repo_but_allowed_for_unknown(self):
        self.assertRejects({"auth": {"type": "oauth2_mcp"}}, "identity metadata is missing")
        self.assertEqual(self.errs({"auth": {"type": "oauth2_mcp"}}, require=False), [])

    def test_unknown_schema_version_rejected(self):
        self.assertRejects(variant(BASE_USER, identitySchemaVersion=2), "identitySchemaVersion")
        self.assertRejects(variant(BASE_USER, identitySchemaVersion=None), "identitySchemaVersion")
        self.assertRejects(variant(BASE_USER, identitySchemaVersion=True), "identitySchemaVersion")

    def test_enums(self):
        self.assertRejects(variant(BASE_USER, identityClass="team_account"), "identityClass")
        self.assertRejects(variant(BASE_USER, defaultOwnerType="team"), "defaultOwnerType")
        self.assertRejects(variant(BASE_USER, credentialCardinality="many"), "credentialCardinality")
        self.assertRejects(variant(BASE_USER, isolationMode="host"), "isolationMode")
        self.assertRejects(variant(BASE_USER, supportsDelegatedSharing="yes"), "boolean")

    def test_owner_types(self):
        self.assertRejects(variant(BASE_USER, supportedOwnerTypes=[]), "non-empty list")
        self.assertRejects(variant(BASE_USER, supportedOwnerTypes=["user", "user"]), "duplicates")
        self.assertRejects(variant(BASE_USER, supportedOwnerTypes=["user", "team"]), "unknown owner")
        self.assertRejects(variant(BASE_USER, defaultOwnerType="workspace"), "defaultOwnerType must be one of")

    def test_credentialless_contradictions(self):
        self.assertRejects(variant(BASE_NONE, auth={"type": "http_bearer"}), "credentialless contradicts")
        self.assertRejects(variant(BASE_NONE, env=[{"name": "X_KEY", "sensitive": True, "required": True}]),
                           "credentialless contradicts")
        self.assertRejects(variant(BASE_NONE, credentialCardinality="one_per_owner"), "requires credentialCardinality none")
        self.assertRejects(variant(BASE_NONE, supportsDelegatedSharing=True), "no credential to share")

    def test_auth_type_none_is_not_a_credential(self):
        self.assertEqual(self.errs(variant(BASE_NONE, auth={"type": "none"})), [])
        self.assertRejects(variant(BASE_USER, auth={"type": "none"}), "declare credentialless")

    def test_auth_injection_counts_as_credential(self):
        inj = {"injection": {"header_name": "X-API-KEY", "header_template": "{TOKEN}"}}
        env = [{"name": "TOKEN", "required": True}]  # sensitive unset on purpose
        self.assertRejects(variant(BASE_NONE, auth=inj, env=env), "credentialless contradicts")
        org = variant(BASE_USER, identityClass="organization_account", supportedOwnerTypes=["user", "workspace"],
                      credentialCardinality="multiple_per_owner", auth=inj, env=env)
        self.assertEqual(self.errs(org), [])

    def test_credentialed_needs_credentials_and_cardinality(self):
        self.assertRejects(variant(BASE_USER, auth=None), "declare credentialless")
        self.assertRejects(variant(BASE_USER, credentialCardinality="none"), "requires credentialCardinality")

    def test_user_account_cannot_allow_shared_owners(self):
        self.assertRejects(variant(BASE_USER, supportedOwnerTypes=["user", "workspace"]), "cannot allow owner type")
        self.assertRejects(variant(BASE_USER, supportedOwnerTypes=["user", "domain"]), "cannot allow owner type")

    def test_sharing_prohibited_by_agent_only_owners(self):
        fm = variant(BASE_USER, defaultOwnerType="agent", supportedOwnerTypes=["agent"])
        self.assertRejects(fm, "agent-only owners")
        self.assertEqual(self.errs(variant(fm, supportsDelegatedSharing=False)), [])

    def test_guidance(self):
        self.assertRejects(variant(BASE_USER, identityGuidance="text"), "mapping")
        self.assertRejects(variant(BASE_USER, identityGuidance={"other": "x"}), "identityGuidance.other")
        self.assertRejects(variant(BASE_USER, identityGuidance={"setup": " "}), "identityGuidance.setup")
        self.assertRejects(variant(BASE_USER, identityGuidance={"setup": "x" * 501}), "identityGuidance.setup")

    def test_fallback_is_least_permissive_and_valid(self):
        fb = dict(mi.FALLBACK, identitySchemaVersion=1, auth={"type": "oauth2_mcp"})
        self.assertEqual(self.errs(fb), [])
        self.assertEqual(mi.FALLBACK["supportedOwnerTypes"], ["user"])
        self.assertFalse(mi.FALLBACK["supportsDelegatedSharing"])
        self.assertEqual(mi.FALLBACK["isolationMode"], "dedicated_gateway")


class GeneratedCatalog(unittest.TestCase):
    def test_generated_catalog_is_current(self):
        r = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "generate-mcp-identity-catalog.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
