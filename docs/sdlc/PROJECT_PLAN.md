# Project Plan & SDLC Phases

Methodology: phased, test-gated delivery. Each phase ends with: code + tests + docs + demo + known limits. No phase marked done without passing acceptance checks.

```mermaid
flowchart LR
  P0[P0 Assess] --> P1[P1 Foundation] --> P2[P2 Ingestion] --> P3[P3 Extraction] --> P4[P4 Correlation]
  P4 --> P5[P5 Capture + Enrichment] --> P6[P6 Payment + Scoring] --> P7[P7 Classify + Verify]
  P7 --> P8[P8 Notices] --> P9[P9 Monitor + Reports] --> P10[P10 Harden + Handover]
```

| Phase | Scope | Exit criteria | Est. (person-weeks) | Status |
|---|---|---|---|---|
| P0 | Requirements review, assumptions, risks, synthetic data plan | Decisions doc approved | 1 | Done |
| P1 | Repo, FastAPI, SQLite+WAL, Alembic, auth, RBAC, audit chain, React shell, responsive nav, design tokens | Login works, RBAC tests pass, audit hash chain verified | 2 | Done (scaffold) |
| P2 | XLSX/CSV upload, SHA-256, field mapping, row validation, dedupe, import summary | Upload synthetic NCRP file → summary w/ rejected rows + reasons | 2 | Done (core) |
| P3 | Regex layer, spaCy context layer, optional Ollama layer, merge w/ source spans | Gold-set P/R/F1 report generated | 2 | Regex done; NLP/LLM pending |
| P4 | Local intel DB, exact/normalised/punycode/fuzzy/homoglyph matching | Match reasons + status labels shown | 1.5 | Exact+fuzzy done |
| P5 | Playwright isolated worker, SSRF guard, failure codes, DNS/WHOIS/TLS adapters (flagged) | SSRF test suite pass; offline → `NOT_RUN_OFFLINE` | 2.5 | SSRF guard done; worker pending |
| P6 | 16 payment red flags, YAML rules, two scores, explanation | Formula unit tests; `NOT_ASSESSED` case | 1.5 | Done (engine) |
| P7 | Hybrid classifier, verification workflow, AI vs human fields separate | Cannot confirm without reviewer action | 1.5 | Verification API done; classifier rule-based |
| P8 | DOCX/PDF drafts from verified only, watermark, doc hash | Pending record blocked from notice | 1 | Pending |
| P9 | APScheduler monitors, diffs, alerts, CSV/XLSX exports w/ formula-injection guard | Diff shown; failed run ≠ no change | 1.5 | Export guard done; scheduler pending |
| P10 | Security tests, dep scan, backup/restore, docs, handover | Acceptance report signed | 1 | Pending |

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| SQLite write concurrency | Lock errors at scale | Single writer queue, WAL, documented limits, PostgreSQL path |
| Unsafe crawling | Legal/security | Capture disabled by default, SSRF guard, isolated worker |
| LLM hallucination | False indicators | Span validation; LLM output = proposal only |
| Tamil-English accuracy | Missed indicators | Measured gold set; no unmeasured claims |
| Legal template misuse | Wrong notices | `[REQUIRES LEGAL REVIEW]` fields, draft watermark, no auto-send |

## Governance sign-offs required before real deployment
Data access authority · legal basis · permitted sources · capture policy · approval matrix · retention · evidence disclosure · notice templates · hosting/encryption/backup.
