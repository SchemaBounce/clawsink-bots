#!/usr/bin/env bash
# validate-manifest.sh must fail a bot that writes a type it cannot read
# (issue #81), and pass one that can.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/tests/bots" "$TMP/bots/probe" "$TMP/catalog"
cp "$SCRIPT_DIR/validate-manifest.sh" "$TMP/tests/bots/"
cp "$SCRIPT_DIR/../../catalog/llm-catalog-snapshot.json" "$TMP/catalog/"

FAILED=0
check() { # <expected exit> <label> <entityTypesRead> <entityTypesWrite>
  cat > "$TMP/bots/probe/BOT.md" <<MANIFEST
---
apiVersion: v1
kind: Bot
metadata:
  name: probe
  version: "1.0.0"
  description: probe
  category: ops
data:
  entityTypesRead: $3
  entityTypesWrite: $4
---
MANIFEST
  bash "$TMP/tests/bots/validate-manifest.sh" probe > "$TMP/out" 2>&1
  local got=$?
  if [ "$got" -ne "$1" ]; then
    echo "FAIL $2: exit $got, expected $1"
    cat "$TMP/out"
    FAILED=1
  else
    echo "PASS $2"
  fi
}

check 1 "write type missing from read list" '["a_findings"]' '["a_findings", "a_alerts"]'
check 1 "read type only shares a prefix"    '["a_alerts_old"]' '["a_alerts"]'
check 0 "write list is a subset"            '["x", "a_alerts"]' '["a_alerts"]'
check 0 "wildcard read"                     '["*"]' '["a_alerts"]'
check 1 "multi-line write list"             '["x"]' $'[\n    "a_alerts"\n  ]'
check 1 "block read list does not borrow the write list" $'\n    - "x"' '["a_alerts"]'
check 0 "block lists, subset"                          $'\n    - "a_alerts"\n    - x' $'\n  - a_alerts'
check 1 "block write list"                             '["x"]' $'\n    - "a_alerts"'

exit $FAILED
