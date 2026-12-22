# Implementation Plan & Tracker

Legend: ✅ done · 🟡 partial · ⬜ pending. Honest status — no fake completion.

## Backend
| # | Task | File(s) | Status |
|---|---|---|---|
| B1 | Settings from env, no secrets in code | `app/core/config.py` | ✅ |
| B2 | SQLite engine, WAL, FK on, session | `app/db/session.py` | ✅ |
| B3 | Core models (users, roles, batches, complaints, indicators, audit, risk, verification) | `app/models/*.py` | ✅ |
| B4 | Remaining tables (captures, monitoring, notices, intel sources...) | `app/models/*.py` | 🟡 models defined, services pending |
| B5 | Alembic migrations config (`alembic.ini`, `alembic/env.py`) | `alembic/` | ✅ |
| B6 | Password hashing (PBKDF2-SHA256), JWT, RBAC dependency | `app/auth/*` | ✅ |
| B7 | Append-only audit w/ hash chain + verify | `app/services/audit.py` | ✅ |
| B8 | NCRP upload: hash, mapping, validation, dedupe, summary | `app/services/ingestion/` | ✅ CSV+XLSX |
| B9 | L1 regex extraction w/ spans, defang handling | `app/services/extraction/rules.py` | ✅ |
| B10 | L2 spaCy context + L3 Ollama span-validated + gold eval | `app/services/extraction/` | ✅ |
| B11 | Correlation exact + fuzzy (RapidFuzz fallback difflib) | `app/services/correlation/` | ✅ |
| B12 | SSRF guard | `app/services/capture/ssrf.py` | ✅ |
| B13 | Playwright worker | `app/workers/capture_worker.py` | ⬜ (offline-guarded) |
| B14 | YAML scoring rules + engine | `scoring_rules/*.yaml`, `app/services/scoring/` | ✅ |
| B15 | Verification workflow | `app/api/v1/ops.py` | ✅ |
| B16 | Draft PDF notices (watermarked, verified-only, SHA-256) | `app/services/notices/generator.py` | ✅ |
| B17 | Monitoring diff engine + alerts + offline guard | `app/services/monitoring/monitor.py` | ✅ (API trigger; cron daemon pending) |
| B18 | CSV export w/ formula-injection guard | `app/services/reporting/export.py` | ✅ |
| B19 | Dashboard metrics from DB | `app/api/v1/dashboard.py` | ✅ |

## Frontend
| # | Task | Status |
|---|---|---|
| F1 | Vite + React 19 + TS + Tailwind v4 | ✅ |
| F2 | Design tokens (yellow/black, neutral, status colours) | ✅ |
| F3 | Responsive app shell: sidebar ≥1024px, drawer + bottom bar on mobile | ✅ |
| F4 | Auth page + token storage + route guard | ✅ |
| F5 | Dashboard w/ live metrics + DEMO label | ✅ |
| F6 | Import screen (upload + summary + rejected rows) | ✅ |
| F7 | Complaints list/detail w/ highlighted source spans | ✅ |
| F8 | Indicators explorer (filter, responsive table→cards) | ✅ |
| F9 | Risk assessment view (rule-by-rule) | ✅ |
| F10 | Human verification queue + action form | ✅ |
| F11 | Audit trail + chain verify | ✅ |
| F12 | Domains, Evidence, Payment, Notices, Monitoring, Reports, Admin | ✅ all 15 nav screens live |
| F13 | Public info page | ✅ |

## Next sprint
B5 Alembic → B10 spaCy → B13 Playwright worker → B16 Notices → B17 scheduler.
