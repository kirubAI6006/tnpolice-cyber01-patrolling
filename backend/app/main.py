from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import core, ops
from app.core import errors
from app.core.config import get_settings
from app.db.session import init_db
from app.services.monitoring.scheduler import scheduler


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    scheduler.start()
    yield
    scheduler.stop()


app = FastAPI(title="CPDI API", version="0.1.0", lifespan=lifespan,
              description="Cyber Patrolling & Digital Intelligence. Intelligence support only.")
errors.install(app)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    if not request.url.path.startswith(("/docs", "/redoc", "/openapi.json")):
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'self'"
        )
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp
app.include_router(core.router, prefix="/api/v1")
app.include_router(ops.router, prefix="/api/v1")


@app.get("/", tags=["health"])
def root():
    return {"service": "CPDI API", "docs": "/docs", "health": "/api/v1/health", "web_ui": "http://127.0.0.1:5173"}


@app.get("/api/v1/health", tags=["health"])
def health():
    s = get_settings()
    return {"status": "ok", "env": s.app_env, "external_network": s.external_network, "llm": bool(s.ollama_url)}
