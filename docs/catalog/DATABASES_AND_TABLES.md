# Databases & Tables

## Databases
| DB | Engine | Location | Purpose |
|---|---|---|---|
| `cpdi.db` | SQLite (WAL) | `data/database/` | All application data |
| APScheduler job store | SQLite table in `cpdi.db` | same | Persistent monitoring jobs |
| Evidence store | Filesystem (not DB) | `data/evidence/` | Original uploads, screenshots, notices (bytes); metadata in `evidence_files` |
| Intel seed | CSV/JSON → `intelligence_sources` + `domains` | `data/demo/` | Local blacklist/whitelist |

Future: PostgreSQL 16 (same SQLAlchemy models).

## Tables
| Table | Purpose | Key columns | Status |
|---|---|---|---|
| `users` | Accounts | id, email, full_name, password_hash, is_active | ✅ |
| `roles` | Role catalogue | id, code (OFFICER/ANALYST/SUPERVISOR/ADMIN) | ✅ |
| `user_roles` | M:N users↔roles | user_id, role_id | ✅ |
| `import_batches` | One per upload | id, filename, sha256, uploaded_by, rows_read/accepted/duplicate/rejected, mapping JSON | ✅ |
| `complaint_source_rows` | Raw row snapshot + rejection reason | batch_id, row_number, raw JSON, fingerprint, status, reason | ✅ |
| `complaints` | Normalised complaint | id, batch_id, ncrp_ack_no, narrative, suspect_details, complaint_date | ✅ |
| `indicators` | Unique (type, normalised) | id, type, normalised_value, intel_status, review_status, first_seen | ✅ |
| `indicator_occurrences` | Each sighting with span | indicator_id, complaint_id, raw_value, source_field, start, end, excerpt, method, confidence | ✅ |
| `domains` | Domain registry | id, name, punycode, intel_status | ✅ |
| `domain_intelligence` | Registrar/DNS/TLS data points | domain_id, field, value, source, retrieved_at, status | ✅ model |
| `intelligence_sources` | Configured sources | id, name, kind, reliability, enabled | ✅ |
| `correlation_matches` | Match results | indicator_id, matched_value, match_type, similarity, source_id, reason | ✅ |
| `website_captures` | Capture attempts | id, requested_url, final_url, http_status, title, text_sha256, screenshot_sha256, failure_code | ✅ model |
| `capture_redirects` | Redirect chain | capture_id, seq, url, status | ✅ model |
| `evidence_files` | File metadata | id, path, sha256, size, mime, created_by | ✅ |
| `payment_findings` | Observed payment methods | capture_id, method, value, context | ✅ model |
| `red_flag_rules` | Rule snapshot from YAML | code, category, weight, version | via YAML |
| `red_flag_observations` | Rule outcomes per target | assessment_id, rule_code, status, evidence_ref | ✅ (`risk_assessment_flags`) |
| `scoring_config_versions` | YAML version + hash | version, sha256, activated_by | 🟡 |
| `risk_assessments` | Score results | id, target, score_type, triggered, applicable, percentage, level, ruleset_version | ✅ |
| `risk_assessment_flags` | Per-rule breakdown | assessment_id, rule_code, weight, status, explanation | ✅ |
| `classification_recommendations` | AI/rule recommendation | id, target, category, confidence, features JSON, model_version | ✅ |
| `human_verifications` | Reviewer decision (separate from AI) | recommendation_id, reviewer_id, action, final_category, remarks | ✅ |
| `notice_templates` | Draft templates | id, category, body, version | ⬜ |
| `generated_notices` | Generated drafts | id, verification_id, sha256, path | ⬜ |
| `monitoring_targets` | Watched domains | id, domain_id, schedule, active | ✅ model |
| `monitor_runs` | Each run | target_id, status, snapshot JSON | ✅ model |
| `monitor_changes` | Diffs | run_id, field, old, new | ✅ model |
| `alerts` | Alerts | id, severity, message, ack_by | ✅ model |
| `audit_events` | Append-only, hash chained | seq, actor_id, action, entity, details, prev_hash, hash | ✅ |
| `application_settings` | Key/value config | key, value JSON, updated_by | ✅ |
| `model_registry` | AI versions | name, version, kind, prompt_version | ✅ |

## Indexes
`indicators(type, normalised_value)` unique · `indicator_occurrences(complaint_id)` · `complaints(batch_id)` · `complaint_source_rows(fingerprint)` · `audit_events(seq)` · `domains(name)` unique.

```mermaid
erDiagram
  users ||--o{ user_roles : has
  roles ||--o{ user_roles : has
  import_batches ||--o{ complaint_source_rows : contains
  import_batches ||--o{ complaints : yields
  complaints ||--o{ indicator_occurrences : mentions
  indicators ||--o{ indicator_occurrences : seen_in
  indicators ||--o{ correlation_matches : matches
  domains ||--o{ domain_intelligence : enriched
  domains ||--o{ website_captures : captured
  website_captures ||--o{ capture_redirects : chain
  website_captures ||--o{ payment_findings : shows
  risk_assessments ||--o{ risk_assessment_flags : explains
  classification_recommendations ||--o{ human_verifications : reviewed
  human_verifications ||--o{ generated_notices : enables
  monitoring_targets ||--o{ monitor_runs : runs
  monitor_runs ||--o{ monitor_changes : diffs
```
