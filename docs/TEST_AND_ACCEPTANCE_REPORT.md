# Test & Acceptance Report

Date: 2026-12-21 · Environment: local pilot (`APP_ENV=demo`, synthetic data only).

## Executed suites
| Suite | Command | Result |
|---|---|---|
| Alembic migration | `python3 -m alembic upgrade head` | Pass (`f72329390326` → `5478bd19efce`) |
| Frontend typecheck + build | `npm run build` (`tsc -b && vite build`) | Pass (4.87s, Recharts + PWA) |
| Frontend unit tests | `npm test` (Vitest + RTL) | 1/1 pass |
| Backend unit + API + security + P1-FINAL gates | `python3 -m pytest -q` | 53/53 pass (8.99s) |
| Extraction gold evaluation | `python3 -m app.services.extraction.evaluate tests/gold/extraction_gold.jsonl` | 20 samples · TP=30 · FP=0 · FN=0 · P=1.00 · R=1.00 · F1=1.00 · Neg FPR=0.0 |

## Verified controls
- Auth & RBAC: bad login 401, unauth 401, officer blocked from admin/verification (403); analyst blocked from audit XLSX (403).
- Ingestion: SHA-256 hash before parse, read-only store, rejects `.xlsm`, optional column mapping override, duplicates + rejected rows w/ reasons.
- Hybrid extraction: L1 regex w/ exact source spans + defang + double-spaced intl phone, L2 spaCy PhraseMatcher (English + Tamil-English cues), L3 Ollama adapter rejecting hallucinated spans not matching `text[start:end]`.
- Correlation: exact, normalised, TLD variation, homoglyph, fuzzy (`TYPO_SIMILARITY`), plus shared infrastructure (IP/NS/TLS) query.
- Capture & Enrichment: SSRF guard (blocks private/loopback/metadata/IPv6/ports), block/CAPTCHA/login detection, offline `NOT_RUN_OFFLINE` / `NOT_QUERIED` guards, passive Playwright worker module ready.
- Payment & Scoring: passive payment element extractor (UPI, QR, crypto, gift card, gateway, bank), 16 payment + 10 website YAML rules, exact formula (`NOT_ASSESSED` on 0 applicable).
- Verification & Notices: mandatory human gate; rejected verification blocked (400); confirmed verification generates watermarked draft PDF and valid OOXML `.docx` (`DRAFT`, `[REQUIRES LEGAL REVIEW]`, SHA-256 stored, audited, no auto-send).
- Monitoring & Reports: snapshot diffs raise HIGH alerts on payment changes; alert ack audited; formula-safe CSV + multi-report XLSX (`indicators`, `complaints`, `audit`).
- Operations: `scripts/backup.sh`, `scripts/restore.sh` (SQLite `.backup` + SHA256SUMS), GitHub Actions CI workflow.

## Remaining pilot-to-production items (require deployment environment / governance)
- Live Playwright E2E + axe accessibility audit in browser against running stack.
- Background APScheduler daemon process for unattended cron runs.
- Formal legal/authority sign-offs listed in `docs/sdlc/PROJECT_PLAN.md`.
