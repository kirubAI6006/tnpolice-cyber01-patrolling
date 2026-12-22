# Services Catalogue

## Runtime services
| Service | Process | Purpose | Depends on | Default |
|---|---|---|---|---|
| API server | FastAPI/uvicorn | REST API, auth, business logic | SQLite | On |
| Web app | Vite / nginx | Responsive SPA | API | On |
| Capture worker | Playwright | Passive screenshots, text, redirects | API queue, egress allowlist | **Off** |
| Enrichment adapters | Python | DNS/WHOIS/TLS lookups | External network flag | **Off** |
| Scheduler | APScheduler | Periodic monitoring runs | SQLite job store | Off until configured |
| Ollama | local LLM | L3 extraction, classification advice | — | Off |

## Backend service modules (`backend/app/services/`)
| Module | Responsibility | Key functions | Spec |
|---|---|---|---|
| `audit.py` | Append-only hash-chained audit | `record()`, `verify_chain()` | §6 |
| `ingestion/importer.py` | Parse CSV/XLSX, hash, map, validate, dedupe | `import_file()` | M3 |
| `extraction/rules.py` | L1 regex with spans, normalisation | `extract()` | M4 |
| `extraction/pipeline.py` | Merge layers, persist indicators | `run_for_complaint()` | M4 |
| `correlation/matcher.py` | Exact / normalised / fuzzy / punycode match | `correlate()` | M5 |
| `capture/ssrf.py` | URL safety check incl. DNS resolution | `assert_public_url()` | M6 |
| `enrichment/` | DNS/WHOIS/TLS adapters (flagged) | pending | M7 |
| `payment/` | Payment element detection | pending | M8 |
| `scoring/engine.py` | YAML rules → scores, explanation | `assess()` | M9 |
| `classification/rules.py` | Feature → category recommendation | `recommend()` | M10 |
| `verification` (router) | Human decisions | API | M11 |
| `notices/` | DOCX/PDF drafts | pending | M12 |
| `monitoring/` | Snapshot diff, alerts | pending | M13 |
| `reporting/export.py` | Safe CSV export | `safe_cell()`, `to_csv()` | M14 |
