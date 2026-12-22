# Deployment Guide

## Local (pilot)
```bash
cp .env.example .env   # set SECRET_KEY, APP_ENV
cd backend && pip install -e ".[dev]" && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000
cd frontend && npm ci && npm run build   # serve dist/ via nginx, proxy /api → :8000
```

## Docker
```bash
docker compose up -d --build                 # api + web
docker compose --profile llm up -d           # + ollama
docker compose --profile capture up -d       # + capture worker (admin approval required)
```

## Production checklist
- [ ] `APP_ENV=prod`, strong `SECRET_KEY`, demo users disabled
- [ ] TLS terminated at reverse proxy
- [ ] Disk encryption on host
- [ ] Nightly backup + monthly restore test
- [ ] Network segmentation; capture worker on separate egress VLAN
- [ ] Governance sign-offs (see PROJECT_PLAN)
