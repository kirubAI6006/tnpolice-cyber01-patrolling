import json, secrets
from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.deps import ADMIN, ALL, ANALYST, OFFICER, current_user, require_roles
from app.auth.security import create_token, verify_password
from app.core.config import get_settings
from app.core.errors import AppError
from app.db.session import get_db
from app.models import (Alert, Complaint, ComplaintSourceRow, CorrelationMatch, Domain, HumanVerification,
                        ImportBatch, Indicator, ClassificationRecommendation, MonitoringTarget,
                        RiskAssessment, User, WebsiteCapture)
from app.schemas import (BatchOut, ComplaintDetail, ComplaintOut, IndicatorDetail, IndicatorOut, LoginIn,
                         MatchOut, Page, SourceRowOut, TokenOut, UserOut, DomainOut)
from app.services import audit
from app.services.correlation.matcher import correlate
from app.services.ingestion.importer import import_file

router = APIRouter()


def paginate(db: Session, stmt, page: int, size: int, schema):
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    rows = db.execute(stmt.offset((page - 1) * size).limit(size)).scalars().all()
    return {"items": [schema.model_validate(r) for r in rows], "total": total, "page": page, "page_size": size}


PG = Query(1, ge=1)
PS = Query(25, ge=1, le=200)


# ---------- auth ----------
@router.post("/auth/login", response_model=TokenOut, tags=["auth"])
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    u = db.execute(select(User).where(User.email == body.email.lower().strip())).scalar_one_or_none()
    if not u or not u.is_active or not verify_password(body.password, u.password_hash):
        audit.record(db, None, "LOGIN_FAILED", "user", None, {"email": body.email[:255]})
        db.commit()
        raise AppError(401, "INVALID_CREDENTIALS", "Invalid email or password")
    s = get_settings()
    if u.is_demo and not s.is_demo:
        raise AppError(403, "DEMO_DISABLED", "Demo accounts are disabled outside APP_ENV=demo")
    audit.record(db, u, "LOGIN", "user", u.id)
    db.commit()
    tok = create_token(u.id, s.secret_key, s.token_hours)
    csrf = secrets.token_urlsafe(24)
    secure = s.app_env == "prod"
    max_age = s.token_hours * 3600
    response.set_cookie("cpdi_session", tok, httponly=True, samesite="lax", secure=secure, max_age=max_age, path="/")
    response.set_cookie("cpdi_csrf", csrf, httponly=False, samesite="lax", secure=secure, max_age=max_age, path="/")
    return TokenOut(access_token=tok)


@router.post("/auth/logout", tags=["auth"])
def logout(response: Response):
    response.delete_cookie("cpdi_session", path="/")
    response.delete_cookie("cpdi_csrf", path="/")
    return {"status": "signed_out"}


@router.get("/auth/me", response_model=UserOut, tags=["auth"])
def me(u: User = Depends(current_user)):
    return u


# ---------- dashboard ----------
@router.get("/dashboard/metrics", tags=["dashboard"])
def metrics(
    batch_id: str | None = None,
    indicator_type: str | None = None,
    intel_status: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(current_user),
):
    c = lambda stmt: db.execute(stmt).scalar_one()  # noqa: E731
    cnt = lambda m, *w: c(select(func.count()).select_from(m).where(*w))  # noqa: E731

    comp_where = [Complaint.batch_id == batch_id] if batch_id else []
    ind_where = []
    if indicator_type:
        ind_where.append(Indicator.type == indicator_type)
    if intel_status:
        ind_where.append(Indicator.intel_status == intel_status)

    by_status = dict(db.execute(select(Indicator.intel_status, func.count()).where(*ind_where).group_by(Indicator.intel_status)).all())
    by_type = dict(db.execute(select(Indicator.type, func.count()).where(*ind_where).group_by(Indicator.type)).all())
    by_level = dict(db.execute(select(RiskAssessment.level, func.count()).group_by(RiskAssessment.level)).all())
    by_action = dict(db.execute(select(HumanVerification.action, func.count()).group_by(HumanVerification.action)).all())
    recent = audit_recent(db)
    return {
        "is_demo": get_settings().is_demo or c(select(func.count()).select_from(ImportBatch).where(ImportBatch.is_demo)) > 0,
        "complaints": cnt(Complaint, *comp_where),
        "batches": cnt(ImportBatch),
        "indicators": cnt(Indicator, *ind_where),
        "unique_domains": cnt(Domain),
        "urls": by_type.get("URL", 0),
        "new_indicators": by_status.get("NEW", 0),
        "previously_reported": by_status.get("PREVIOUSLY_REPORTED", 0),
        "blacklist_confirmed": by_status.get("BLACKLISTED_CONFIRMED", 0),
        "suspected": by_status.get("SUSPECTED", 0) + by_status.get("REPORTED", 0),
        "under_monitoring": cnt(MonitoringTarget, MonitoringTarget.active),
        "pending_reviews": cnt(ClassificationRecommendation, ClassificationRecommendation.review_state == "PENDING_REVIEW"),
        "verification_outcomes": by_action,
        "captures_ok": cnt(WebsiteCapture, WebsiteCapture.status == "DONE"),
        "captures_failed": cnt(WebsiteCapture, WebsiteCapture.status == "FAILED"),
        "high_critical": by_level.get("HIGH", 0) + by_level.get("CRITICAL", 0),
        "alerts_open": cnt(Alert, Alert.acknowledged_by.is_(None)),
        "by_type": by_type,
        "by_status": by_status,
        "recent_activity": recent,
    }


def audit_recent(db: Session):
    from app.models import AuditEvent
    rows = db.execute(select(AuditEvent).order_by(AuditEvent.seq.desc()).limit(8)).scalars()
    return [{"seq": e.seq, "at": e.at, "actor": e.actor_email, "action": e.action, "entity": e.entity_type} for e in rows]


# ---------- imports ----------
@router.get("/imports", response_model=Page[BatchOut], tags=["imports"])
def list_batches(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(require_roles(*ALL))):
    return paginate(db, select(ImportBatch).order_by(ImportBatch.created_at.desc()), page, page_size, BatchOut)


@router.post("/imports", tags=["imports"])
async def upload(file: UploadFile = File(...), mapping: str | None = Form(default=None),
                 db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ADMIN))):
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = await file.read(limit + 1)
    override = None
    if mapping:
        try:
            override = json.loads(mapping)
        except json.JSONDecodeError:
            raise AppError(400, "INVALID_MAPPING", "mapping must be valid JSON")
    sm = import_file(db, u, file.filename or "upload", data, override)
    return sm.__dict__


@router.get("/imports/{batch_id}", tags=["imports"])
def batch_detail(batch_id: str, db: Session = Depends(get_db), _=Depends(require_roles(*ALL))):
    b = db.get(ImportBatch, batch_id) or _404()
    rows = db.execute(select(ComplaintSourceRow).where(ComplaintSourceRow.batch_id == batch_id,
                      ComplaintSourceRow.status != "ACCEPTED").order_by(ComplaintSourceRow.row_number)).scalars()
    return {"batch": BatchOut.model_validate(b), "issues": [SourceRowOut.model_validate(r) for r in rows]}


def _404():
    raise AppError(404, "NOT_FOUND", "Record not found")


# ---------- complaints ----------
@router.get("/complaints", response_model=Page[ComplaintOut], tags=["complaints"])
def complaints(batch_id: str | None = None, q: str | None = Query(None, max_length=200), page: int = PG,
               page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    st = select(Complaint).order_by(Complaint.created_at.desc())
    if batch_id:
        st = st.where(Complaint.batch_id == batch_id)
    if q:
        like = f"%{q}%"
        st = st.where(Complaint.narrative.ilike(like) | Complaint.ncrp_ack_no.ilike(like))
    return paginate(db, st, page, page_size, ComplaintOut)


@router.get("/complaints/{cid}", response_model=ComplaintDetail, tags=["complaints"])
def complaint(cid: str, db: Session = Depends(get_db), u: User = Depends(current_user)):
    c = db.get(Complaint, cid) or _404()
    audit.record(db, u, "VIEW_COMPLAINT", "complaint", cid)
    db.commit()
    return c


# ---------- indicators ----------
@router.get("/indicators", response_model=Page[IndicatorOut], tags=["indicators"])
def indicators(type: str | None = None, intel_status: str | None = None, review_status: str | None = None,
               q: str | None = Query(None, max_length=200), page: int = PG, page_size: int = PS,
               db: Session = Depends(get_db), _=Depends(current_user)):
    st = select(Indicator).order_by(Indicator.occurrence_count.desc(), Indicator.created_at.desc())
    if type:
        st = st.where(Indicator.type == type)
    if intel_status:
        st = st.where(Indicator.intel_status == intel_status)
    if review_status:
        st = st.where(Indicator.review_status == review_status)
    if q:
        st = st.where(Indicator.normalised_value.ilike(f"%{q.lower()}%"))
    return paginate(db, st, page, page_size, IndicatorOut)


@router.get("/indicators/{iid}", response_model=IndicatorDetail, tags=["indicators"])
def indicator(iid: str, db: Session = Depends(get_db), _=Depends(current_user)):
    i = db.get(Indicator, iid) or _404()
    out = IndicatorDetail.model_validate(i)
    out.matches = [MatchOut.model_validate(m) for m in db.execute(
        select(CorrelationMatch).where(CorrelationMatch.indicator_id == iid)).scalars()]
    return out


@router.post("/indicators/{iid}/correlate", response_model=list[MatchOut], tags=["indicators"])
def run_correlation(iid: str, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST, ADMIN))):
    i = db.get(Indicator, iid) or _404()
    ms = correlate(db, i)
    audit.record(db, u, "CORRELATION_RUN", "indicator", iid, {"matches": len(ms)})
    db.commit()
    return ms


@router.get("/domains", response_model=Page[DomainOut], tags=["domains"])
def domains(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    return paginate(db, select(Domain).order_by(Domain.created_at.desc()), page, page_size, DomainOut)
