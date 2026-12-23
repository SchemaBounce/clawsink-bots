#!/usr/bin/env bash

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
BOT_DIR="$ROOT_DIR/bots/demand-signal-scout"
BOT="$BOT_DIR/BOT.md"
TOOLS="$BOT_DIR/TOOLS.md"
NORTH_STAR="$BOT_DIR/data-seeds/zone1-north-star.json"
ENTITY_TYPES="$BOT_DIR/data-seeds/zone2-entity-types.json"
TEAM="$ROOT_DIR/templates/sales-team/TEMPLATE.md"
[ -f "$TEAM" ] || TEAM="$ROOT_DIR/teams/sales-team/TEAM.md"  # alias window (dec-189)
FAILURES=0

fail() {
  echo "FAIL: $1"
  FAILURES=$((FAILURES + 1))
}

pass() {
  echo "PASS: $1"
}

if grep -q 'key: icp_definition' "$BOT" && jq -e '.seeds | any(.key == "icp_definition")' "$NORTH_STAR" >/dev/null; then
  pass "canonical ICP key is consistent"
else
  fail "BOT.md and North Star seed must use icp_definition"
fi

if grep -q 'key: ideal_customer_profile' "$BOT" || jq -e '.seeds | any(.key == "ideal_customer_profile")' "$NORTH_STAR" >/dev/null; then
  fail "legacy ideal_customer_profile remains in active setup or seed"
else
  pass "legacy ICP key is migration-only"
fi

for entity in prospect_signals company_buying_signals content_opportunities acquisition_queue outreach_drafts receipt; do
  if jq -e --arg entity "$entity" '.entityTypes | any(.name == $entity)' "$ENTITY_TYPES" >/dev/null; then
    pass "entity contract exists: $entity"
  else
    fail "missing entity contract: $entity"
  fi
done

for connector in exa reddit youtube hubspot; do
  if grep -q "ref: tools/$connector" "$BOT"; then
    pass "connector declared: $connector"
  else
    fail "missing connector declaration: $connector"
  fi
done

for contract in 'Acquisition Priority Score' 'Company Buying Signal Contract' 'Content Opportunity Contract' 'Daily Acquisition Queue Contract' 'Feedback And Attribution'; do
  if grep -q "## $contract" "$TOOLS"; then
    pass "tool contract exists: $contract"
  else
    fail "missing tool contract: $contract"
  fi
done

SCOUT_VERSION="$(awk '/^  version: / { gsub(/"/, "", $2); print $2; exit }' "$ROOT_DIR/bots/demand-signal-scout/BOT.md")"
if grep -q "bots/demand-signal-scout@$SCOUT_VERSION" "$TEAM"; then
  pass "Sales team pins the current Demand Signal Scout ($SCOUT_VERSION)"
else
  fail "Sales team must pin demand-signal-scout@$SCOUT_VERSION"
fi

if grep -q '<run_context>.runId' "$BOT" && \
   grep -q '<run_context>.runId' "$TOOLS" && \
   grep -q 'Never substitute a timestamp, task id, hash, or invented identifier' "$TOOLS" && \
   ! grep -q 'occurredAtHash' "$TOOLS"; then
  pass "receipts require the canonical platform run id without fabricated fallback"
else
  fail "receipt identity must come only from <run_context>.runId"
fi

if grep -q '## Prospect Eligibility Gate' "$TOOLS" && \
   grep -q 'Treat `source_allowlist` as deny-by-default' "$BOT" && \
   jq -e '.entityTypes[] | select(.name == "prospect_signals") | .fields.eligibilityEvidence.required == true' "$ENTITY_TYPES" >/dev/null; then
  pass "prospect eligibility and allowlist gates are enforced"
else
  fail "prospect signals must require eligibility evidence and deny off-allowlist results"
fi

if grep -q 'northstar:icp_definition' "$BOT" && grep -q 'northstar:conversion_url' "$BOT" && ! grep -q 'bot:demand-signal-scout:northstar' "$BOT"; then
  pass "North Star reads use canonical Zone 1 namespaces"
else
  fail "North Star reads must use canonical northstar:{key} namespaces"
fi

if grep -q 'The YouTube connector can read comments and post comment replies; it does not publish Community posts, Shorts, or videos\.' "$TOOLS"; then
  pass "YouTube capability boundary is explicit"
else
  fail "YouTube publishing capability boundary is missing"
fi

if grep -q 'The current `contractVersion` is `2`' "$TOOLS" && \
   grep -q 'final required write for every pass' "$TOOLS" && \
   grep -q '`content_opportunities.status` may be `proposed`; `acquisition_queue.status` may not' "$BOT" && \
   grep -q 'legacy queue statuses such as `pending_human_action`, `proposed`, or `proposed_with_blocker`' "$BOT" && \
   jq -e '[.entityTypes[] | select(.name == "prospect_signals" or .name == "company_buying_signals" or .name == "content_opportunities" or .name == "acquisition_queue" or .name == "outreach_drafts" or .name == "receipt") | .fields.contractVersion.enum == ["2"]] | all' "$ENTITY_TYPES" >/dev/null; then
  pass "legacy records are quarantined and current writes are versioned"
else
  fail "current records must be versioned and legacy records must not enter new queues"
fi

if grep -q 'Use the deterministic id `queue_{YYYYMMDD}_{candidateType}_{candidateId}`' "$TOOLS" && \
   grep -q 'recommendedAction.*exactly one of' "$TOOLS" && \
   grep -q 'Use entity type exactly `receipt`' "$TOOLS"; then
  pass "queue writes and run receipts use exact contracts"
else
  fail "queue writes and run receipts must use exact deterministic contracts"
fi

if grep -q 'They cannot become prospect signals, support content opportunities, or enter the acquisition queue\.' "$TOOLS" && \
   grep -q 'Create `content_opportunities` only when the configured minimum number of current, policy-eligible prospect signals' "$BOT"; then
  pass "generic content cannot seed acquisition candidates"
else
  fail "generic content must be excluded from signals, opportunities, and queues"
fi

if [ "$FAILURES" -gt 0 ]; then
  echo "$FAILURES demand-signal contract check(s) failed"
  exit 1
fi

echo "All demand-signal contract checks passed"
