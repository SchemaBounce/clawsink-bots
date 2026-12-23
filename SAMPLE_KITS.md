# Sample Kits

This file is the reference list of sample-data kit identifiers. Backend and client developers
read it to map a domain template to a kit, and a kit identifier to fixture rows.
No code parses this file. `tests/data-kits/test_sample_kits.py` keeps it correct.

## Vocabulary

- The kit identifier is the directory name under `data-kits/`. It is also `metadata.name` in that kit's `KIT.md`.
- The fixture rows are in `data-kits/<kit>/sample-data.json`, under the top-level `records` key.
- `records` maps each entity type name (for example `eng_incidents`) to a list of rows.
- Every row of a fixture is small and fake. A kit has 1 to 8 rows per entity type, so it is small to seed.
- One kit covers one business function.
- The names `crm` and `devops` do not exist as kits. Use `sales` or `customer-service` for CRM-style rows, and `engineering` for deploy and incident rows.

## Domain template to sample kit

Every domain template under `templates/` is in this table. The kit column is the identifier to seed.

| Domain template | Sample kit | Source | Entity types (rows) |
|---|---|---|---|
| `customer-service-team` | `customer-service` | own kit | cs_contacts (5), cs_tickets (5), cs_conversations (3), cs_feedback (4), cs_nps_responses (4) |
| `sales-team` | `sales` | own kit | sal_companies (4), sal_contacts (5), sal_deals (4), sal_interactions (3), sal_market_signals (4) |
| `engineering-team` | `engineering` | own kit | eng_incidents (4), eng_deployments (4), eng_services (4), eng_runbooks (3), eng_tasks (5), eng_sprints (2), eng_risks (2) |
| `data-team` | `data` | own kit | dat_pipelines (5), dat_quality_checks (4), dat_anomalies (3), dat_schemas (2), dat_lineage_nodes (4) |
| `hr-team` | `hr` | own kit | hr_employees (8), hr_onboarding_tasks (7), hr_leave_requests (6), hr_performance_reviews (5), hr_policies (6) |
| `leadership-team` | `leadership` | own kit | ldr_strategic_goals (3), ldr_okrs (3), ldr_exec_briefings (1), ldr_decision_log (3) |
| `finance-team` | `finance` | own kit | fin_transactions (6), fin_invoices (4), fin_budgets (4), fin_recurring (4), fin_fraud_signals (3) |
| `legal-compliance-team` | `legal-compliance` | own kit | leg_matters (4), leg_controls (4), leg_policies (3), leg_audit_findings (3), leg_deadlines (4), leg_regulatory_changes (3) |
| `marketing-team` | `marketing` | own kit | mkt_campaigns (4), mkt_content (4), mkt_social_posts (3), mkt_leads (5), mkt_brand_assets (4) |
| `operations-team` | `operations` | own kit | ops_suppliers (4), ops_inventory (5), ops_orders (4), ops_shipments (4), ops_price_rules (3) |
| `product-team` | `product` | own kit | prd_user_segments (4), prd_sprints (3), prd_features (4), prd_experiments (3), prd_research_sessions (2) |
| `seo-growth` | `marketing` | fallback | same as `marketing` |
| `str-property-management` | `operations` | fallback | same as `operations` |

## Fallback rows

`seo-growth` and `str-property-management` do not bundle a data kit in `TEMPLATE.md`.
They use the kit of the nearest business function:

- `seo-growth` is a marketing domain (`domain: marketing`). It uses the `marketing` sample kit.
- `str-property-management` runs bookings, supplies and turnovers. It uses the `operations` sample kit.

A fallback only chooses which fixture rows a quickstart seeds. It does not install the kit
into the template, and it does not change `TEMPLATE.md`.

## Keeping this file correct

`tests/data-kits/test_sample_kits.py` runs in `tests/validate-all.sh`. It fails when:

- a domain template is missing from the table, or the table names a template that does not exist;
- a template that bundles a kit in `dataKits` names a different kit in the table;
- a kit has no `sample-data.json`, or the entity types and row counts in the table differ from the file;
- a fallback names a kit that does not exist.

When you add a kit or a domain template, add its row here in the same commit.
