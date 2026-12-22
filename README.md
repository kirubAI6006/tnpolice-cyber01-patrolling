# Cyber Patrolling & Digital Intelligence (CPDI)

Local-first, human-in-the-loop intelligence support platform for cyber patrolling officers.
Web + mobile responsive. **Prototype. Intelligence support only. Does not determine guilt, establish ownership, or replace investigation, legal review, or authorised human decision-making.**

## Quick start

```bash
# backend
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m app.seed            # synthetic DEMO data + demo users
uvicorn app.main:app --reload # http://localhost:8000/docs

# frontend
cd frontend && npm install && npm run dev   # http://localhost:5173
```

Demo login (synthetic, DEMO env only): `officer@demo.local` / `analyst@demo.local` / `supervisor@demo.local` / `admin@demo.local`, password set via `DEMO_PASSWORD` in `.env` (default `ChangeMe-Demo-2026`).

## Doc index

| Area | File |
|---|---|
| Project plan & SDLC phases | [docs/sdlc/PROJECT_PLAN.md](docs/sdlc/PROJECT_PLAN.md) |
| AI SDLC lifecycle | [docs/sdlc/AI_SDLC.md](docs/sdlc/AI_SDLC.md) |
| Implementation tracker | [docs/sdlc/IMPLEMENTATION_PLAN.md](docs/sdlc/IMPLEMENTATION_PLAN.md) |
| Requirements traceability | [docs/sdlc/REQUIREMENTS_TRACEABILITY.md](docs/sdlc/REQUIREMENTS_TRACEABILITY.md) |
| Test strategy | [docs/sdlc/TEST_STRATEGY.md](docs/sdlc/TEST_STRATEGY.md) |
| Tech stack (all layers) | [docs/stack/TECH_STACK.md](docs/stack/TECH_STACK.md) |
| Frontend stack | [docs/stack/FRONTEND.md](docs/stack/FRONTEND.md) |
| Backend stack | [docs/stack/BACKEND.md](docs/stack/BACKEND.md) |
| AI/ML stack | [docs/stack/AI_ML.md](docs/stack/AI_ML.md) |
| DevOps / infra | [docs/stack/DEVOPS.md](docs/stack/DEVOPS.md) |
| Services catalogue | [docs/catalog/SERVICES.md](docs/catalog/SERVICES.md) |
| Database & tables | [docs/catalog/DATABASES_AND_TABLES.md](docs/catalog/DATABASES_AND_TABLES.md) |
| API endpoints | [docs/catalog/API_ENDPOINTS.md](docs/catalog/API_ENDPOINTS.md) |
| Frontend modules & screens | [docs/catalog/FRONTEND_MODULES.md](docs/catalog/FRONTEND_MODULES.md) |
| Folder & file structure | [docs/catalog/FOLDER_STRUCTURE.md](docs/catalog/FOLDER_STRUCTURE.md) |
| Architecture | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Design system | [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) |
| Security & privacy | [docs/SECURITY_AND_PRIVACY.md](docs/SECURITY_AND_PRIVACY.md) |
| Evidence handling | [docs/EVIDENCE_HANDLING.md](docs/EVIDENCE_HANDLING.md) |
| Scoring methodology | [docs/SCORING_METHODOLOGY.md](docs/SCORING_METHODOLOGY.md) |
| AI model card | [docs/AI_MODEL_CARD.md](docs/AI_MODEL_CARD.md) |
| Decisions & assumptions | [docs/DECISIONS_AND_ASSUMPTIONS.md](docs/DECISIONS_AND_ASSUMPTIONS.md) |
| Deployment | [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) |
| Officer / admin guides | [docs/USER_GUIDE_OFFICER.md](docs/USER_GUIDE_OFFICER.md), [docs/USER_GUIDE_ADMIN.md](docs/USER_GUIDE_ADMIN.md) |
| Public purpose | [docs/PUBLIC_PURPOSE_AND_LIMITATIONS.md](docs/PUBLIC_PURPOSE_AND_LIMITATIONS.md) |
| Test & acceptance report | [docs/TEST_AND_ACCEPTANCE_REPORT.md](docs/TEST_AND_ACCEPTANCE_REPORT.md) |

Source spec: [Antigravity_01_Cyber_Patrolling_Digital_Intelligence.md](Antigravity_01_Cyber_Patrolling_Digital_Intelligence.md)
