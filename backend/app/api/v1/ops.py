from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse, PlainTextResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.core import PG, PS, _404, paginate
from app.auth.deps import ADMIN, ANALYST, OFFICER, SUPERVISOR, current_user, require_roles
from app.core.config import get_settings
from app.core.errors import AppError
from app.db.session import get_db
from app.models import (Alert, ApplicationSetting, AuditEvent, ClassificationRecommendation, Complaint, Domain,
                        DomainIntelligence, EvidenceFile, GeneratedNotice, HumanVerification, Indicator,
                        IntelligenceSource, IntelRecord, MonitoringTarget, PaymentFinding, RedFlagRule,
                        RiskAssessment, RiskAssessmentFlag, ScoringConfigVersion, User, WebsiteCapture)
from app.schemas import (AssessIn, AssessmentOut, AuditOut, CaptureIn, CaptureOut, ClassifyIn, IntelRecordIn,
                         MonitorRunIn, MonitorTargetIn, MonitorTargetOut, NoticeIn, NoticeOut, Page, PaymentFindingIn,
                         PaymentFindingOut, RecommendationOut, RuleWeightsIn, UserOut, VerificationOut, VerifyIn)
from app.services import audit
from app.services.capture.ssrf import UnsafeURL, assert_public_url
from app.services.classification.rules import CATEGORIES, MODEL, recommend
from app.services.correlation.matcher import correlate, shared_infrastructure
from app.services.enrichment.adapter import enrich_domain
from app.services.extraction.evaluate import evaluate_file
from app.services.monitoring.monitor import run_check
from app.services.notices.generator import generate_draft
from app.services.reporting.export import to_csv, to_xlsx
from app.services.scoring.engine import assess, load_ruleset, update_rule_weights

router = APIRouter()


# ---------- risk ----------
@router.get("/risk/rules", tags=["risk"])
def rules(score_type: str = Query("PAYMENT", pattern="^(PAYMENT|WEBSITE)$"), _=Depends(current_user)):
    return load_ruleset(score_type)


@router.post("/risk/assess", response_model=AssessmentOut, tags=["risk"])
def do_assess(body: AssessIn, db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, ADMIN))):
    r = assess(body.score_type, {k: v.model_dump() for k, v in body.observations.items()})
    flags = r.pop("flags")
    r.pop("thresholds_note")
    a = RiskAssessment(target_type=body.target_type, target_ref=body.target_ref, assessed_by=u.id, **r)
    a.flags = [RiskAssessmentFlag(**f.__dict__) for f in flags]
    db.add(a)
    db.flush()
    audit.record(db, u, "RISK_ASSESSED", "risk_assessment", a.id,
                 {"level": a.level, "pct": a.percentage, "ruleset": a.ruleset_version})
    db.commit()
    return a


@router.get("/risk", response_model=Page[AssessmentOut], tags=["risk"])
def list_risk(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    return paginate(db, select(RiskAssessment).order_by(RiskAssessment.created_at.desc()), page, page_size, AssessmentOut)


@router.get("/risk/{aid}", response_model=AssessmentOut, tags=["risk"])
def get_risk(aid: str, db: Session = Depends(get_db), _=Depends(current_user)):
    return db.get(RiskAssessment, aid) or _404()


# ---------- classification & verification ----------
@router.post("/classifications", response_model=RecommendationOut, tags=["verification"])
def classify(body: ClassifyIn, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST, ADMIN))):
    i = db.get(Indicator, body.indicator_id) or _404()
    narr = list({o.complaint.narrative for o in i.occurrences if o.complaint})
    reviewed = [
        (rec.target_ref, hv.final_category)
        for hv, rec in db.execute(
            select(HumanVerification, ClassificationRecommendation)
            .join(ClassificationRecommendation, ClassificationRecommendation.id == HumanVerification.recommendation_id)
            .where(HumanVerification.final_category.is_not(None))
            .limit(100)
        ).all()
    ]
    r = recommend(narr, i.intel_status, i.type, reviewed_examples=reviewed)
    rec = ClassificationRecommendation(target_type="INDICATOR", target_ref=i.normalised_value, indicator_id=i.id,
                                       model_name=MODEL[0], model_version=MODEL[1], requested_by=u.id, **r)
    db.add(rec)
    i.review_status = "PENDING_REVIEW"
    db.flush()
    audit.record(db, u, "CLASSIFICATION_RECOMMENDED", "recommendation", rec.id, {"category": rec.category})
    db.commit()
    return rec


@router.get("/classifications/categories", tags=["verification"])
def categories(_=Depends(current_user)):
    return CATEGORIES


@router.get("/verifications/queue", response_model=Page[RecommendationOut], tags=["verification"])
def queue(page: int = PG, page_size: int = PS, db: Session = Depends(get_db),
          _=Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    st = select(ClassificationRecommendation).where(
        ClassificationRecommendation.review_state.in_(["PENDING_REVIEW", "REQUIRES_FURTHER_EXAMINATION"])
    ).order_by(ClassificationRecommendation.created_at)
    return paginate(db, st, page, page_size, RecommendationOut)


@router.post("/verifications", response_model=VerificationOut, tags=["verification"])
def verify(body: VerifyIn, db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, SUPERVISOR))):
    rec = db.get(ClassificationRecommendation, body.recommendation_id) or _404()
    if rec.review_state not in ("PENDING_REVIEW", "REQUIRES_FURTHER_EXAMINATION"):
        raise AppError(409, "ALREADY_REVIEWED", "Recommendation already has a final review")
    final = {"ACCEPT": rec.category, "REJECT": None, "BENIGN_FALSE_POSITIVE": "BENIGN",
             "REQUIRES_FURTHER_EXAMINATION": None, "MODIFY_CATEGORY": body.final_category}[body.action]
    if body.action == "MODIFY_CATEGORY" and body.final_category not in CATEGORIES:
        raise AppError(422, "INVALID_CATEGORY", "final_category must be a supported category")
    hv = HumanVerification(recommendation_id=rec.id, reviewer_id=u.id, ai_category=rec.category,
                           action=body.action, final_category=final,
                           remarks=body.remarks, evidence_refs=body.evidence_refs)
    db.add(hv)
    rec.review_state = "REQUIRES_FURTHER_EXAMINATION" if body.action == "REQUIRES_FURTHER_EXAMINATION" else "REVIEWED"
    if rec.indicator_id:
        ind = db.get(Indicator, rec.indicator_id)
        ind.review_status = {"ACCEPT": "CONFIRMED", "MODIFY_CATEGORY": "CONFIRMED", "REJECT": "REJECTED",
                             "BENIGN_FALSE_POSITIVE": "BENIGN_FALSE_POSITIVE"}.get(body.action, "REQUIRES_FURTHER_EXAMINATION")
    db.flush()
    audit.record(db, u, "HUMAN_VERIFICATION", "recommendation", rec.id, {"action": body.action, "final": final})
    db.commit()
    return hv


# ---------- passive capture ----------
@router.post("/captures", response_model=CaptureOut, tags=["evidence"])
def request_capture(body: CaptureIn, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST))):
    s = get_settings()
    try:
        assert_public_url(body.url, resolve=s.external_network)
    except UnsafeURL as e:
        raise AppError(400, "UNSAFE_URL", f"URL rejected: {e}")
    cap = WebsiteCapture(requested_url=body.url, requested_by=u.id,
                         status="QUEUED" if s.external_network else "FAILED",
                         failure_code=None if s.external_network else "NOT_RUN_OFFLINE")
    db.add(cap)
    db.flush()
    audit.record(db, u, "CAPTURE_REQUESTED", "capture", cap.id, {"status": cap.status})
    db.commit()
    return cap


@router.get("/captures", response_model=Page[CaptureOut], tags=["evidence"])
def captures(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    return paginate(db, select(WebsiteCapture).order_by(WebsiteCapture.created_at.desc()), page, page_size, CaptureOut)


@router.get("/captures/{cid}/screenshot", tags=["evidence"])
def capture_screenshot(cid: str, db: Session = Depends(get_db), u: User = Depends(current_user)):
    cap = db.get(WebsiteCapture, cid) or _404()
    ev = db.get(EvidenceFile, cap.screenshot_file_id) if cap.screenshot_file_id else None
    if not ev:
        raise AppError(404, "NO_SCREENSHOT", "No screenshot file stored for this capture")
    audit.record(db, u, "VIEW_SCREENSHOT", "website_capture", cid, {"sha256": ev.sha256})
    db.commit()
    return FileResponse(ev.stored_path, media_type="image/png", headers={"Cache-Control": "no-store"})


@router.post("/indicators/{iid}/triage", tags=["indicators"])
def one_click_triage(iid: str, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST, ADMIN))):
    """Agentic enrichment pipeline: correlate -> domain enrich (offline-safe) -> hybrid classify."""
    ind = db.get(Indicator, iid) or _404()
    matches = correlate(db, ind)
    enriched = 0
    if ind.type in ("DOMAIN", "URL"):
        host = ind.normalised_value.split("/")[0]
        dom = db.execute(select(Domain).where(Domain.name == host)).scalar_one_or_none()
        if dom:
            enriched = len(enrich_domain(db, u, dom))
    narr = list({o.complaint.narrative for o in ind.occurrences if o.complaint})
    reviewed = [
        (rec.target_ref, hv.final_category)
        for hv, rec in db.execute(
            select(HumanVerification, ClassificationRecommendation)
            .join(ClassificationRecommendation, ClassificationRecommendation.id == HumanVerification.recommendation_id)
            .where(HumanVerification.final_category.is_not(None))
            .limit(100)
        ).all()
    ]
    r = recommend(narr, ind.intel_status, ind.type, reviewed_examples=reviewed)
    rec = ClassificationRecommendation(target_type="INDICATOR", target_ref=ind.normalised_value, indicator_id=ind.id,
                                       model_name=MODEL[0], model_version=MODEL[1], requested_by=u.id, **r)
    db.add(rec)
    ind.review_status = "PENDING_REVIEW"
    db.flush()
    audit.record(db, u, "AGENTIC_TRIAGE_RUN", "indicator", ind.id,
                 {"matches": len(matches), "enriched": enriched, "recommended": rec.category})
    db.commit()
    return {"indicator_id": ind.id, "intel_status": ind.intel_status, "matches": len(matches),
            "enriched_records": enriched, "recommendation_id": rec.id, "recommended_category": rec.category}


@router.get("/verifications", response_model=Page[VerificationOut], tags=["verification"])
def list_verifications(page: int = PG, page_size: int = PS, db: Session = Depends(get_db),
                       _=Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    return paginate(db, select(HumanVerification).order_by(HumanVerification.created_at.desc()), page, page_size, VerificationOut)


# ---------- payment findings ----------
@router.get("/payment/findings", response_model=Page[PaymentFindingOut], tags=["payment"])
def list_payments(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    return paginate(db, select(PaymentFinding).order_by(PaymentFinding.created_at.desc()), page, page_size, PaymentFindingOut)


@router.post("/payment/findings", response_model=PaymentFindingOut, tags=["payment"])
def add_payment(body: PaymentFindingIn, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST, ADMIN))):
    _ = db.get(WebsiteCapture, body.capture_id) or _404()
    pf = PaymentFinding(**body.model_dump())
    db.add(pf)
    db.flush()
    audit.record(db, u, "PAYMENT_FINDING_RECORDED", "payment_finding", pf.id, {"method": pf.method})
    db.commit()
    return pf


# ---------- notices (Phase 8: verified only, draft watermark, no auto-send) ----------
@router.get("/notices", response_model=Page[NoticeOut], tags=["notices"])
def list_notices(page: int = PG, page_size: int = PS, db: Session = Depends(get_db),
                 _=Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    return paginate(db, select(GeneratedNotice).order_by(GeneratedNotice.created_at.desc()), page, page_size, NoticeOut)


@router.post("/notices", response_model=NoticeOut, tags=["notices"])
def create_notice(body: NoticeIn, db: Session = Depends(get_db), u: User = Depends(require_roles(SUPERVISOR, ADMIN))):
    return generate_draft(db, u, body.verification_id)


@router.get("/notices/{nid}/download", tags=["notices"])
def download_notice(nid: str, format: str = Query("pdf", pattern="^(pdf|docx)$"),
                    db: Session = Depends(get_db), u: User = Depends(require_roles(SUPERVISOR, ADMIN))):
    gn = db.get(GeneratedNotice, nid) or _404()
    if format == "docx":
        ev = db.get(EvidenceFile, gn.docx_file_id) if gn.docx_file_id else None
        if not ev:
            _404()
        audit.record(db, u, "NOTICE_DRAFT_DOWNLOADED", "generated_notice", gn.id,
                     {"sha256": ev.sha256, "format": "docx", "version": gn.version})
        db.commit()
        return FileResponse(ev.stored_path,
                            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            filename=ev.original_name or f"draft-notice-{gn.id[:8]}.docx")
    ev = db.get(EvidenceFile, gn.evidence_file_id) or _404()
    audit.record(db, u, "NOTICE_DRAFT_DOWNLOADED", "generated_notice", gn.id,
                 {"sha256": ev.sha256, "format": "pdf", "version": gn.version})
    db.commit()
    return FileResponse(ev.stored_path, media_type="application/pdf", filename=ev.original_name or "draft-notice.pdf")


# ---------- domain enrichment & shared infrastructure ----------
@router.post("/domains/{did}/enrich", tags=["domains"])
def run_enrich(did: str, db: Session = Depends(get_db), u: User = Depends(require_roles(OFFICER, ANALYST, ADMIN))):
    d = db.get(Domain, did) or _404()
    rows = enrich_domain(db, u, d)
    return [{"field": r.field, "value": r.value, "source": r.source, "status": r.status, "confidence": r.confidence} for r in rows]


@router.get("/domains/{did}/intelligence", tags=["domains"])
def domain_intel(did: str, db: Session = Depends(get_db), _=Depends(current_user)):
    _ = db.get(Domain, did) or _404()
    rows = db.execute(select(DomainIntelligence).where(DomainIntelligence.domain_id == did)
                      .order_by(DomainIntelligence.created_at.desc())).scalars().all()
    return {
        "records": [{"field": r.field, "value": r.value, "source": r.source, "status": r.status,
                     "confidence": r.confidence, "created_at": r.created_at} for r in rows],
        "shared_infrastructure": shared_infrastructure(db, did),
    }


# ---------- monitoring & alerts (Phase 9) ----------
@router.get("/monitoring/targets", response_model=Page[MonitorTargetOut], tags=["monitoring"])
def list_targets(page: int = PG, page_size: int = PS, db: Session = Depends(get_db), _=Depends(current_user)):
    return paginate(db, select(MonitoringTarget).order_by(MonitoringTarget.created_at.desc()), page, page_size, MonitorTargetOut)


@router.post("/monitoring/targets", response_model=MonitorTargetOut, tags=["monitoring"])
def add_target(body: MonitorTargetIn, db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    _ = db.get(Domain, body.domain_id) or _404()
    t = MonitoringTarget(domain_id=body.domain_id, schedule_cron=body.schedule_cron, added_by=u.id)
    db.add(t)
    db.flush()
    audit.record(db, u, "MONITOR_TARGET_ADDED", "monitoring_target", t.id, {"domain_id": body.domain_id})
    db.commit()
    return t


@router.post("/monitoring/targets/{tid}/run", tags=["monitoring"])
def trigger_monitor(tid: str, body: MonitorRunIn | None = None, db: Session = Depends(get_db),
                    u: User = Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    run, changes = run_check(db, u, tid, body.snapshot if body else None)
    return {
        "run_id": run.id, "status": run.status, "snapshot": run.snapshot, "created_at": run.created_at,
        "changes": [{"field": c.field, "old": c.old_value, "new": c.new_value} for c in changes],
    }


@router.get("/alerts", tags=["monitoring"])
def alerts(db: Session = Depends(get_db), _=Depends(current_user)):
    return [{"id": a.id, "severity": a.severity, "message": a.message, "acknowledged_by": a.acknowledged_by,
             "created_at": a.created_at}
            for a in db.execute(select(Alert).order_by(Alert.created_at.desc()).limit(100)).scalars()]


@router.post("/alerts/{aid}/ack", tags=["monitoring"])
def ack_alert(aid: str, db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    a = db.get(Alert, aid) or _404()
    a.acknowledged_by = u.id
    audit.record(db, u, "ALERT_ACKNOWLEDGED", "alert", a.id)
    db.commit()
    return {"id": a.id, "acknowledged_by": u.id}


@router.get("/admin/evaluation", tags=["admin"])
def eval_gold(_=Depends(require_roles(SUPERVISOR, ADMIN))):
    gold = Path(__file__).resolve().parents[3] / "tests/gold/extraction_gold.jsonl"
    return evaluate_file(gold)


@router.put("/admin/scoring-rules/{score_type}", tags=["admin"])
def save_scoring_rules(score_type: str, body: RuleWeightsIn, db: Session = Depends(get_db),
                       u: User = Depends(require_roles(ADMIN))):
    st = score_type.upper()
    if st not in ("PAYMENT", "WEBSITE"):
        raise AppError(400, "INVALID_SCORE_TYPE", "score_type must be PAYMENT or WEBSITE")
    try:
        rs = update_rule_weights(st, body.weights, body.version)
    except ValueError as e:
        raise AppError(422, "INVALID_WEIGHTS", str(e))
    cfg = ScoringConfigVersion(score_type=st, version=rs["version"], yaml_sha256=rs["sha256"], approved_by=u.id)
    db.add(cfg)
    db.flush()
    for r in rs["rules"]:
        db.add(RedFlagRule(config_version_id=cfg.id, code=r["code"], category=r["category"],
                           weight=float(r["weight"]), title=r["title"], definition=r))
    audit.record(db, u, "SCORING_RULES_UPDATED", "scoring_config", cfg.id,
                 {"score_type": st, "version": rs["version"], "sha256": rs["sha256"]})
    db.commit()
    return {"version": rs["version"], "sha256": rs["sha256"], "rules_count": len(rs["rules"])}


@router.post("/admin/intel-records", tags=["admin"])
def add_intel_record(body: IntelRecordIn, db: Session = Depends(get_db),
                     u: User = Depends(require_roles(SUPERVISOR, ADMIN))):
    src = db.execute(select(IntelligenceSource).where(IntelligenceSource.name == body.source_name)).scalar_one_or_none()
    if not src:
        kind = "WHITELIST" if body.status == "WHITELISTED" else "BLACKLIST"
        src = IntelligenceSource(name=body.source_name, kind=kind, reliability="HIGH")
        db.add(src)
        db.flush()
    rec = IntelRecord(source_id=src.id, type=body.type.upper(), value=body.value.strip().lower(),
                      status=body.status, source_date=datetime.now(timezone.utc).date().isoformat())
    db.add(rec)
    db.flush()
    audit.record(db, u, "INTEL_RECORD_ADDED", "intel_record", rec.id, {"value": rec.value, "status": rec.status})
    db.commit()
    return {"id": rec.id, "type": rec.type, "value": rec.value, "status": rec.status, "source": src.name}


# ---------- reports ----------
@router.get("/reports/indicators.csv", response_class=PlainTextResponse, tags=["reports"])
def export_indicators(db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    rows = db.execute(select(Indicator).order_by(Indicator.type)).scalars()
    body = to_csv(["indicator_id", "type", "normalised_value", "intel_status", "review_status", "occurrences"],
                  ([i.id, i.type, i.normalised_value, i.intel_status, i.review_status, i.occurrence_count] for i in rows),
                  [f"Generated {datetime.now(timezone.utc).isoformat()} by {u.email}",
                   "Intelligence support only. Not a determination of guilt or ownership."])
    audit.record(db, u, "EXPORT", "report", "indicators.csv")
    db.commit()
    return PlainTextResponse(body, media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=indicators.csv"})


@router.get("/reports/{kind}.xlsx", tags=["reports"])
def export_xlsx(kind: str, db: Session = Depends(get_db), u: User = Depends(require_roles(ANALYST, SUPERVISOR, ADMIN))):
    meta = [f"Generated {datetime.now(timezone.utc).isoformat()} by {u.email}",
            "Intelligence support only. Not a determination of guilt or ownership."]
    if kind == "indicators":
        rows = db.execute(select(Indicator).order_by(Indicator.type)).scalars()
        data = to_xlsx("Indicators", ["indicator_id", "type", "normalised_value", "intel_status", "review_status", "occurrences"],
                       ([i.id, i.type, i.normalised_value, i.intel_status, i.review_status, i.occurrence_count] for i in rows), meta)
    elif kind == "complaints":
        rows = db.execute(select(Complaint).order_by(Complaint.created_at.desc())).scalars()
        data = to_xlsx("Complaints", ["complaint_id", "batch_id", "ncrp_ack_no", "date", "district", "category"],
                       ([c.id, c.batch_id, c.ncrp_ack_no, c.complaint_date, c.district, c.category] for c in rows), meta)
    elif kind == "audit":
        if not set(u.role_codes) & {SUPERVISOR, ADMIN}:
            raise AppError(403, "FORBIDDEN", "Audit export requires SUPERVISOR or ADMIN")
        rows = db.execute(select(AuditEvent).order_by(AuditEvent.seq.desc())).scalars()
        data = to_xlsx("Audit", ["seq", "at", "actor", "action", "entity_type", "entity_id", "hash"],
                       ([e.seq, e.at.isoformat(), e.actor_email, e.action, e.entity_type, e.entity_id, e.hash] for e in rows), meta)
    else:
        raise AppError(404, "NOT_FOUND", "Supported XLSX reports: indicators, complaints, audit")
    audit.record(db, u, "EXPORT", "report", f"{kind}.xlsx")
    db.commit()
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f"attachment; filename=cpdi-{kind}.xlsx"})


# ---------- audit ----------
@router.get("/audit", response_model=Page[AuditOut], tags=["audit"])
def audit_list(page: int = PG, page_size: int = PS, db: Session = Depends(get_db),
               _=Depends(require_roles(SUPERVISOR, ADMIN))):
    return paginate(db, select(AuditEvent).order_by(AuditEvent.seq.desc()), page, page_size, AuditOut)


@router.get("/audit/verify", tags=["audit"])
def audit_verify(db: Session = Depends(get_db), _=Depends(require_roles(SUPERVISOR, ADMIN))):
    return audit.verify_chain(db)


# ---------- admin ----------
@router.get("/admin/users", response_model=list[UserOut], tags=["admin"])
def users(db: Session = Depends(get_db), _=Depends(require_roles(ADMIN))):
    return db.execute(select(User).order_by(User.email)).scalars().all()


@router.get("/admin/settings", tags=["admin"])
def settings(db: Session = Depends(get_db), _=Depends(require_roles(ADMIN))):
    s = get_settings()
    stored = {r.key: r.value for r in db.execute(select(ApplicationSetting)).scalars()}
    return {"app_env": s.app_env, "external_network_enabled": s.external_network,
            "llm_enabled": bool(s.ollama_url), "max_upload_mb": s.max_upload_mb, "max_rows": s.max_rows, **stored}
