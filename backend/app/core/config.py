from functools import lru_cache
from pathlib import Path
import os
import secrets

ROOT = Path(__file__).resolve().parents[3]


class Settings:
    def __init__(self) -> None:
        self.app_env = os.getenv("APP_ENV", "demo")
        key = os.getenv("SECRET_KEY")
        if not key and self.app_env == "prod":
            raise RuntimeError("SECRET_KEY required in prod")
        self.secret_key = key or secrets.token_urlsafe(48)
        self.data_dir = Path(os.getenv("DATA_DIR", ROOT / "data")).resolve()
        self.database_url = os.getenv("DATABASE_URL", f"sqlite:///{self.data_dir / 'database' / 'cpdi.db'}")
        self.max_upload_mb = int(os.getenv("MAX_UPLOAD_MB", "20"))
        self.max_rows = int(os.getenv("MAX_ROWS", "50000"))
        self.external_network = os.getenv("EXTERNAL_NETWORK_ENABLED", "false").lower() == "true"
        self.monitor_scheduler_enabled = os.getenv("MONITOR_SCHEDULER_ENABLED", "false").lower() == "true"
        self.monitor_interval_seconds = int(os.getenv("MONITOR_INTERVAL_SECONDS", "3600"))
        self.ollama_url = os.getenv("OLLAMA_URL", "")
        self.demo_password = os.getenv("DEMO_PASSWORD", "ChangeMe-Demo-2026" if self.app_env == "demo" else "")
        self.token_hours = 8

    @property
    def is_demo(self) -> bool:
        return self.app_env == "demo"


@lru_cache
def get_settings() -> Settings:
    return Settings()
