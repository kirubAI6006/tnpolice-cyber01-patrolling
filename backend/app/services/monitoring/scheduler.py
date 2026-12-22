"""Periodic monitoring scheduler (Phase 9). Disabled unless MONITOR_SCHEDULER_ENABLED=true.
No aggressive polling (min 300s interval); pauses target if blocked; failed run != no change.
"""
import logging
import threading

from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import MonitoringTarget, User
from app.services.monitoring.monitor import run_check

log = logging.getLogger("cpdi.scheduler")


class MonitorScheduler:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        s = get_settings()
        if not s.monitor_scheduler_enabled or self._thread:
            return
        interval = max(300, s.monitor_interval_seconds)
        self._thread = threading.Thread(target=self._loop, args=(interval,), daemon=True, name="cpdi-monitor")
        self._thread.start()
        log.info("Monitor scheduler started (interval=%ss)", interval)

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None

    def _loop(self, interval: int) -> None:
        while not self._stop.wait(interval):
            self.run_once()

    def run_once(self) -> int:
        db = SessionLocal()
        ran = 0
        try:
            sys_user = db.execute(select(User).where(User.is_active.is_(True)).limit(1)).scalar_one_or_none()
            if not sys_user:
                return 0
            targets = db.execute(select(MonitoringTarget).where(MonitoringTarget.active.is_(True))).scalars().all()
            for t in targets:
                run, _ = run_check(db, sys_user, t.id)
                ran += 1
                if run.status in ("ACCESS_DENIED", "BLOCKED"):
                    t.active = False
                    db.commit()
        except Exception:
            log.exception("Monitor scheduler cycle error")
        finally:
            db.close()
        return ran


scheduler = MonitorScheduler()
