"""Periodic Monitoring & Diff Engine (Phase 9). Offline-safe: failed run never equals no change."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AppError
from app.models import Alert, Domain, MonitorChange, MonitorRun, MonitoringTarget, User
from app.services import audit

TRACKED_FIELDS = ("ip", "dns_ns", "hosting", "registrar", "tls_issuer", "payment_gateway",
                  "payment_id", "blacklist_status", "availability")


def run_check(db: Session, user: User, target_id: str, snapshot_override: dict | None = None) -> tuple[MonitorRun, list[MonitorChange]]:
    t = db.get(MonitoringTarget, target_id)
    if not t:
        raise AppError(404, "NOT_FOUND", "Monitoring target not found")
    dom = db.get(Domain, t.domain_id)
    s = get_settings()

    if snapshot_override is None and not s.external_network:
        run = MonitorRun(target_id=t.id, status="NOT_RUN_OFFLINE", snapshot={})
        db.add(run)
        db.flush()
        audit.record(db, user, "MONITOR_RUN", "monitoring_target", t.id, {"status": "NOT_RUN_OFFLINE"})
        db.commit()
        return run, []

    prev = db.execute(select(MonitorRun).where(
        MonitorRun.target_id == t.id, MonitorRun.status == "COMPLETED"
    ).order_by(MonitorRun.created_at.desc()).limit(1)).scalar_one_or_none()

    snap = {k: str(v) for k, v in (snapshot_override or {}).items() if k in TRACKED_FIELDS and v is not None}
    run = MonitorRun(target_id=t.id, status="COMPLETED", snapshot=snap)
    db.add(run)
    db.flush()

    changes: list[MonitorChange] = []
    if prev:
        old = prev.snapshot or {}
        for k in TRACKED_FIELDS:
            ov, nv = old.get(k), snap.get(k)
            if ov != nv and (ov is not None or nv is not None):
                ch = MonitorChange(run_id=run.id, field=k, old_value=ov, new_value=nv)
                db.add(ch)
                changes.append(ch)
        if changes:
            sev = "HIGH" if any(c.field in ("payment_id", "payment_gateway", "blacklist_status") for c in changes) else "MEDIUM"
            fields_str = ", ".join(c.field for c in changes)
            db.add(Alert(severity=sev, message=f"Domain {dom.name if dom else t.domain_id} changed: {fields_str}", ref=run.id))

    audit.record(db, user, "MONITOR_RUN", "monitoring_target", t.id, {"status": "COMPLETED", "changes": len(changes)})
    db.commit()
    return run, changes
