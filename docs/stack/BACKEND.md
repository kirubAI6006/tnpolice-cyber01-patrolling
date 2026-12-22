# Backend Stack

## Layering
`api (routers)` → `services (business logic)` → `models (SQLAlchemy)` → `db (session)`.
Routers only validate + authorise + call services. No SQL in routers beyond simple queries.

## Conventions
- IDs: UUID4 strings (no sequential public IDs).
- Timestamps: UTC, timezone-aware ISO 8601.
- JSON columns: `JSON` type (TEXT in SQLite) with Pydantic-validated shape.
- Errors: `{"error": {"code": "STRING_CODE", "message": "...", "details": {}}}`; no stack traces.
- Pagination: `?page=1&page_size=25` → `{items, total, page, page_size}`.
- Every write emits audit event (hash-chained).

## SQLite settings
`PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000`.
Pilot limits: single node, ~10 concurrent users, writes serialized. Migrate to PostgreSQL beyond that (models portable).

## Env vars (`.env.example`)
| Var | Purpose | Default |
|---|---|---|
| `APP_ENV` | `demo`/`dev`/`prod` | `demo` |
| `SECRET_KEY` | JWT signing (required in prod) | random per boot in demo |
| `DATABASE_URL` | SQLAlchemy URL | `sqlite:///../data/database/cpdi.db` |
| `DATA_DIR` | evidence/upload root (outside web root) | `../data` |
| `MAX_UPLOAD_MB` | upload limit | `20` |
| `MAX_ROWS` | import row limit | `50000` |
| `EXTERNAL_NETWORK_ENABLED` | capture/enrichment | `false` |
| `OLLAMA_URL` | local LLM | empty (disabled) |
| `DEMO_PASSWORD` | demo user password | `ChangeMe-Demo-2026` |

## Run
```bash
uvicorn app.main:app --reload
pytest -q
```
