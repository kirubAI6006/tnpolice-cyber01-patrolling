"""Append-only, SHA-256 hash-chained audit log."""
import hashlib, json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditEvent, User, now

GENESIS = "0" * 64


def _digest(prev: str, e: AuditEvent) -> str:
    body = json.dumps(
        {"seq": e.seq, "at": e.at.replace(tzinfo=None).isoformat(), "actor": e.actor_id, "action": e.action,
         "entity": [e.entity_type, e.entity_id], "details": e.details},
        sort_keys=True, default=str,
    )
    return hashlib.sha256((prev + body).encode()).hexdigest()


def record(db: Session, actor: User | None, action: str, entity_type: str | None = None,
           entity_id: str | None = None, details: dict | None = None) -> AuditEvent:
    last = db.execute(select(AuditEvent).order_by(AuditEvent.seq.desc()).limit(1)).scalar_one_or_none()
    prev = last.hash if last else GENESIS
    e = AuditEvent(seq=(last.seq + 1) if last else 1, at=now().replace(microsecond=0),
                   actor_id=actor.id if actor else None, actor_email=actor.email if actor else None,
                   action=action, entity_type=entity_type, entity_id=entity_id,
                   details=details or {}, prev_hash=prev, hash="")
    e.hash = _digest(prev, e)
    db.add(e)
    db.flush()
    return e


def verify_chain(db: Session) -> dict:
    prev, n = GENESIS, 0
    for e in db.execute(select(AuditEvent).order_by(AuditEvent.seq)).scalars():
        n += 1
        if e.prev_hash != prev or _digest(prev, e) != e.hash:
            return {"valid": False, "checked": n, "broken_at_seq": e.seq}
        prev = e.hash
    return {"valid": True, "checked": n, "broken_at_seq": None}
