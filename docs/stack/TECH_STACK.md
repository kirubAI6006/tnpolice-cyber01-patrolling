# Tech Stack — All Layers

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Frontend framework | React + TypeScript | 19 / 5.x | Component UI |
| Build | Vite | 6.x | Dev server, bundling |
| Styling | Tailwind CSS (v4, `@tailwindcss/vite`) | 4.x | Utility CSS, design tokens via `@theme` |
| Components | Hand-built accessible primitives (shadcn-style) | — | Buttons, badges, tables, drawers |
| Icons | lucide-react | latest | Consistent stroke icons |
| Server state | TanStack Query | 5.x | Fetch, cache, retries |
| Client state | React Context (auth only) | — | Avoid global store |
| Routing | React Router | 7.x | Client routes + guards |
| Backend | Python + FastAPI | 3.11+ / 0.11x+ | Typed REST API, OpenAPI |
| Validation | Pydantic v2 | 2.x | Request/response schemas |
| ORM | SQLAlchemy 2.x | 2.0 | Portable models (SQLite→PostgreSQL path) |
| Migrations | Alembic | 1.13+ | Schema versions |
| Database | SQLite (WAL, FK on) | 3.4x | Local-first single node |
| Auth | PBKDF2-SHA256 (hashlib) + JWT HS256 (PyJWT) | — | Local credentials |
| Spreadsheet | openpyxl, csv | 3.1 | NCRP XLSX/CSV ingest, exports |
| NLP | regex + spaCy (`en_core_web_sm`) | 3.7 | Hybrid extraction |
| LLM (optional) | Ollama local (e.g. `llama3.1:8b`) | — | Advisory extraction/classification |
| Similarity | RapidFuzz (fallback difflib) | 3.x | Typosquat matching |
| Rules | YAML + safe evaluator (no `eval`) | PyYAML 6 | Scoring config |
| Capture | Playwright + Chromium, isolated container | 1.4x | Passive screenshots |
| Documents | python-docx, ReportLab | — | Draft notices |
| Scheduler | APScheduler (SQLAlchemy job store) | 3.10 | Monitoring |
| Testing | pytest, httpx, Vitest, RTL, Playwright | — | Coverage |
| Packaging | Docker Compose | v2 | Reproducible deploy |

Details: [FRONTEND.md](FRONTEND.md) · [BACKEND.md](BACKEND.md) · [AI_ML.md](AI_ML.md) · [DEVOPS.md](DEVOPS.md)
