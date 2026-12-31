#!/usr/bin/env bash
# Master validation script — runs all validators.
# Exit 0 if all pass, exit 1 on any failure.
#
# Usage: ./validate-all.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
FAILURES=0

echo "=== Validating Skill References (skills/schemabounce + registry: only, dec-202) ==="
if ! bash "$SCRIPT_DIR/skills/validate-format.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Tool Pack Manifests ==="
if ! bash "$SCRIPT_DIR/packs/validate-manifest.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Tool Pack References ==="
if ! bash "$SCRIPT_DIR/packs/validate-references.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Bot SOUL.md ==="
if ! bash "$SCRIPT_DIR/bots/validate-soul.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Bot Manifests ==="
if ! bash "$SCRIPT_DIR/bots/validate-manifest.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Bot Manifest Read-Back Check: tests (issue #81) ==="
if ! bash "$SCRIPT_DIR/bots/test-read-back.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Shipped Content (plugin pins, approval wording, competitor names) ==="
if ! python3 "$SCRIPT_DIR/content/check-content.py" || ! python3 "$SCRIPT_DIR/content/test_check_content.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Goal Templates (outcomes, not output volume, dec-292) ==="
if ! python3 "$SCRIPT_DIR/../scripts/check-goal-templates.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Cross-References ==="
if ! bash "$SCRIPT_DIR/bots/validate-integrity.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Manifests and data seeds match what core-api decodes (#5) ==="
if ! python3 "$SCRIPT_DIR/bots/test_validate_contract.py" || ! python3 "$SCRIPT_DIR/bots/validate_contract.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Demand Signal Contract ==="
if ! bash "$SCRIPT_DIR/bots/validate-demand-signal-contract.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Sales Pipeline Contract ==="
if ! bash "$SCRIPT_DIR/bots/validate-sales-pipeline-contract.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating MCP Server Manifests (tools/**) ==="
if ! bash "$SCRIPT_DIR/tools/validate-manifest.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== MCP Identity Metadata: unit tests + generated catalog is current ==="
if ! python3 "$SCRIPT_DIR/tools/test_mcp_identity.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Manifest Index: index.json is current ==="
if ! python3 "$SCRIPT_DIR/tools/test_manifest_index.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating MCP Server Versions and Changelogs ==="
if ! python3 "$SCRIPT_DIR/tools/check-manifest-versions.py" || ! python3 "$SCRIPT_DIR/tools/test_manifest_versions.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Managed-auth MCP servers must not require credentials (#39) ==="
if ! python3 "$SCRIPT_DIR/tools/test_managed_auth_required.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating GitHub MCP Author Rules (dec-335) ==="
if ! python3 "$SCRIPT_DIR/tools/check-github-author-rules.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Rule Manifests (rules/**) ==="
if ! bash "$SCRIPT_DIR/rules/validate-manifest.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Rule Enforce Targets: unit tests ==="
if ! python3 "$SCRIPT_DIR/rules/test_enforce_targets.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Validating Git Hooks (version bump keeps HEAD, index, and worktree in sync) ==="
if ! bash "$SCRIPT_DIR/hooks/test-version-bump.sh"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

echo "=== Sample Kits: SAMPLE_KITS.md matches templates and fixtures ==="
if ! python3 "$SCRIPT_DIR/data-kits/test_sample_kits.py"; then
  FAILURES=$((FAILURES + 1))
fi
echo ""

if [ $FAILURES -gt 0 ]; then
  echo "❌ $FAILURES validation suite(s) had failures"
  exit 1
else
  echo "✅ All validations passed"
  exit 0
fi
