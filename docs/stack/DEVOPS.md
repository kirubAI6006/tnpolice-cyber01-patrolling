# DevOps & Infrastructure

## Containers (docker-compose.yml)
| Service | Image | Port | Network | Notes |
|---|---|---|---|---|
| `api` | python:3.12-slim | 8000 | internal | non-root, mounts `./data` |
| `web` | node build → nginx:alpine | 8080 | internal + host | serves SPA, proxies `/api` |
| `capture-worker` | mcr.microsoft.com/playwright/python | — | `egress` (allowlisted) | read-only FS, no host mounts, disabled by default (`profiles: [capture]`) |
| `ollama` | ollama/ollama | 11434 | internal only | optional (`profiles: [llm]`) |

## Data dirs
`data/database/` SQLite · `data/evidence/` read-only originals + captures · `data/uploads/` · `data/demo/`. All git-ignored.

## Backup
Nightly `sqlite3 cpdi.db ".backup backup-YYYYMMDD.db"` + tar evidence dir + SHA-256 manifest. Restore drill monthly. Keys stored separately (KMS/HSM per authority policy).

## CI (suggested)
lint (ruff, eslint) → pytest → vitest → build → `pip-audit` + `npm audit` → container scan.

## Environments
`demo` (synthetic, DEMO banner) · `dev` · `prod` (requires SECRET_KEY, demo users disabled).
