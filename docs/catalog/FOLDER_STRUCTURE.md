# Folder & File Structure

```text
tnpolice-01-cyber-patrolling/
├── README.md                                  # Quick start + master doc index
├── .env.example                               # Safe environment template (no secrets)
├── .gitignore                                 # Excludes DB, evidence, uploads, secrets, builds
├── docker-compose.yml                         # Local-first containers (api, web; optional llm/capture)
├── docs/
│   ├── ARCHITECTURE.md                        # System diagram, request flow, offline rules
│   ├── DESIGN_SYSTEM.md                       # Tokens, typography, status-to-tone, responsive rules
│   ├── SYSTEM_OVERVIEW.md                     # Executive summary
│   ├── SECURITY_AND_PRIVACY.md                # Mandatory security controls & privacy boundaries
│   ├── EVIDENCE_HANDLING.md                   # SHA-256 integrity, read-only storage, chain-of-custody limits
│   ├── SCORING_METHODOLOGY.md                 # Payment + website risk formula & thresholds
│   ├── AI_MODEL_CARD.md                       # Model scope, limits, human oversight
│   ├── DECISIONS_AND_ASSUMPTIONS.md           # Architecture decisions & open governance assumptions
│   ├── DEPLOYMENT_GUIDE.md                    # Local pilot, Docker, production checklist
│   ├── USER_GUIDE_OFFICER.md                  # Cyber patrolling officer guide (web + mobile)
│   ├── USER_GUIDE_ADMIN.md                    # System administrator guide
│   ├── PUBLIC_PURPOSE_AND_LIMITATIONS.md      # Public-facing explanation
│   ├── TEST_AND_ACCEPTANCE_REPORT.md          # Executed test results + known gaps
│   ├── sdlc/
│   │   ├── PROJECT_PLAN.md                    # Phases P0–P10, exit criteria, risks
│   │   ├── AI_SDLC.md                         # 8-stage AI lifecycle, prompt contract, eval
│   │   ├── IMPLEMENTATION_PLAN.md             # Live backend + frontend implementation tracker
│   │   ├── REQUIREMENTS_TRACEABILITY.md       # Spec modules M1–M14 -> code -> API -> UI -> tests
│   │   └── TEST_STRATEGY.md                   # Unit, API, E2E, security, responsive checks
│   ├── stack/
│   │   ├── TECH_STACK.md                      # Master stack table
│   │   ├── FRONTEND.md                        # React 19, Vite, Tailwind v4, responsive breakpoints
│   │   ├── BACKEND.md                         # FastAPI, SQLAlchemy 2, SQLite WAL, env vars
│   │   ├── AI_ML.md                           # L1 regex, L2 spaCy, L3 Ollama, scoring, guardrails
│   │   └── DEVOPS.md                          # Docker Compose profiles, backups, CI
│   └── catalog/
│       ├── SERVICES.md                        # Runtime services & backend service modules
│       ├── DATABASES_AND_TABLES.md            # SQLite DB, evidence FS, 32 tables + ER diagram
│       ├── API_ENDPOINTS.md                   # /api/v1 endpoints, RBAC, frontend callers
│       ├── FRONTEND_MODULES.md                # All 15 nav screens + shared components
│       └── FOLDER_STRUCTURE.md                # This file
├── backend/
│   ├── pyproject.toml                         # Dependencies + pytest config
│   ├── scoring_rules/
│   │   ├── payment_v1.yaml                    # 16 payment red-flag rules
│   │   └── website_v1.yaml                    # 10 website risk rules
│   ├── app/
│   │   ├── main.py                            # FastAPI entry, CORS, error handler, /health
│   │   ├── seed.py                            # Synthetic DEMO data & users seeder
│   │   ├── core/                              # config.py, errors.py
│   │   ├── db/                                # session.py (SQLite WAL + FK pragmas)
│   │   ├── models/                            # __init__.py (all portable SQLAlchemy models)
│   │   ├── schemas/                           # __init__.py (Pydantic v2 request/response schemas)
│   │   ├── auth/                              # security.py (PBKDF2+JWT), deps.py (RBAC)
│   │   ├── api/v1/                            # core.py (auth/dashboard/imports/complaints/indicators), ops.py (risk/verify/capture/reports/audit/admin)
│   │   └── services/
│   │       ├── audit.py                       # Append-only hash-chained audit log
│   │       ├── ingestion/importer.py          # CSV/XLSX parser, SHA-256, mapping, dedupe
│   │       ├── extraction/                    # rules.py (L1 regex+spans), pipeline.py
│   │       ├── correlation/matcher.py         # Exact, normalised, TLD, homoglyph, fuzzy
│   │       ├── capture/ssrf.py                # SSRF guard (blocks private/loopback/metadata)
│   │       ├── scoring/engine.py              # YAML rule scoring engine
│   │       ├── classification/rules.py        # Rule-based category recommendation
│   │       └── reporting/export.py            # CSV export + formula-injection guard
│   └── tests/
│       ├── conftest.py                        # Isolated temp DB + TestClient + demo seed
│       ├── test_units.py                      # Extraction, SSRF, scoring, export guard
│       └── test_api.py                        # Auth, RBAC, import, correlate, verify, capture, audit
├── frontend/
│   ├── package.json                           # React 19, Router 7, TanStack Query 5, Tailwind 4, Vitest
│   ├── vite.config.ts                         # Vite + Tailwind plugin + /api proxy + Vitest jsdom
│   ├── tsconfig.json                          # Strict TS + @/* path alias
│   ├── index.html                             # Responsive viewport + IBM Plex fonts
│   └── src/
│       ├── main.tsx                           # Entry point
│       ├── App.tsx                            # Router + QueryClient + Auth guard
│       ├── index.css                          # Tailwind v4 @theme design tokens + a11y focus
│       ├── types/index.ts                     # Shared API TypeScript interfaces
│       ├── services/api.ts                    # Fetch client, bearer auth, CSV download
│       ├── features/auth/                     # AuthProvider.tsx, LoginPage.tsx
│       ├── components/                        # AppShell.tsx (sidebar+drawer+bottom tabs), DataTable.tsx (table->cards), ui.tsx, ui.test.tsx
│       └── pages/                             # Dashboard, Imports, Complaints, ComplaintDetail, Indicators, Risk, Verification, Audit, Secondary (Domains/Evidence/Reports/Admin/About/Placeholder)
└── data/
    └── demo/
        └── ncrp_sample.csv                    # Synthetic NCRP sample (6 valid, 1 dup, 1 rejected)
```
