"""Seed roles, demo users, local intel, and a synthetic NCRP batch. DEMO ONLY."""
import hashlib
from pathlib import Path

from sqlalchemy import select

from app.auth.security import hash_password
from app.core.config import get_settings
from app.db.session import SessionLocal, init_db
from app.models import (Alert, ClassificationRecommendation, Domain, DomainIntelligence, HumanVerification,
                        ImportBatch, Indicator, IntelligenceSource, IntelRecord, ModelRegistry, MonitorChange,
                        MonitorRun, MonitoringTarget, PaymentFinding, RiskAssessment, RiskAssessmentFlag,
                        Role, User, WebsiteCapture, GeneratedNotice)
from app.services.classification.rules import MODEL as CLS_MODEL, recommend
from app.services.ingestion.importer import import_file
from app.services.notices.generator import generate_draft
from app.services.payment.extractor import extract_payment_findings
from app.services.scoring.engine import assess

ROLES = {"OFFICER": "Cyber Patrolling Officer", "ANALYST": "Analyst / Reviewer",
         "SUPERVISOR": "Supervisor / Nodal Officer", "ADMIN": "System Administrator"}
DEMO = Path(__file__).resolve().parents[2] / "data" / "demo"

INTEL = [
    ("Demo Confirmed Blacklist", "BLACKLIST", "HIGH", [
        ("DOMAIN", "quick-loan-approve.xyz", "BLACKLISTED_CONFIRMED"),
        ("DOMAIN", "tnebillpay-update.in", "BLACKLISTED_CONFIRMED"),
        ("UPI", "rewards.claim@ybl", "BLACKLISTED_CONFIRMED"),
        ("PHONE", "+919876500011", "PREVIOUSLY_ACTIONED")]),
    ("Demo Community Reports", "BLACKLIST", "LOW", [
        ("DOMAIN", "dailytask-earn.online", "REPORTED"),
        ("DOMAIN", "sbi-kyc-verify.com", "SUSPECTED")]),
    ("Demo Whitelist", "WHITELIST", "HIGH", [
        ("DOMAIN", "tnebnet.org", "WHITELISTED"), ("DOMAIN", "onlinesbi.sbi", "WHITELISTED")]),
]


def main() -> None:
    s = get_settings()
    if not s.is_demo:
        raise SystemExit("Seeding demo data is only allowed when APP_ENV=demo")
    init_db()
    db = SessionLocal()
    roles = {}
    for code, name in ROLES.items():
        r = db.execute(select(Role).where(Role.code == code)).scalar_one_or_none() or Role(code=code, name=name)
        db.add(r)
        roles[code] = r
    db.flush()
    users = {}
    for code in ROLES:
        email = f"{code.lower()}@demo.local"
        u = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if not u:
            u = User(email=email, full_name=f"Demo {ROLES[code]}", password_hash=hash_password(s.demo_password),
                     is_demo=True, roles=[roles[code]])
            db.add(u)
        users[code] = u
    if not db.execute(select(IntelligenceSource)).first():
        for name, kind, rel, recs in INTEL:
            src = IntelligenceSource(name=name, kind=kind, reliability=rel)
            db.add(src)
            db.flush()
            for t, v, st in recs:
                db.add(IntelRecord(source_id=src.id, type=t, value=v, status=st, source_date="2026-11-30"))
        db.add(ModelRegistry(name="rules-extractor", version="1.0", kind="rules"))
        db.add(ModelRegistry(name="rule-classifier", version="1.0", kind="rules"))
    db.commit()
    sample = DEMO / "ncrp_sample.csv"
    if not db.execute(select(ImportBatch)).first():
        sm = import_file(db, users["OFFICER"], sample.name, sample.read_bytes())
        print(f"Seeded batch {sm.batch_id}: {sm.accepted} accepted, {sm.duplicate} dup, {sm.rejected} rejected, {sm.indicators} indicator hits")

    # Seed synthetic website captures & passive payment findings for demo visibility
    if not db.execute(select(WebsiteCapture)).first():
        demo_caps = [
            ("dailytask-earn.online", "https://dailytask-earn.online/register", "Daily Task Earn — Register",
             "Unlock VIP tasks by paying Rs 5000 via UPI task.pay01@okaxis or scan this QR."),
            ("quick-loan-approve.xyz", "https://quick-loan-approve.xyz/apply", "Instant Loan Approval",
             "Pay processing fee to UPI rewards.claim@ybl or IMPS transfer to personal bank account."),
            ("stockpro-trading.top", "https://stockpro-trading.top/app", "StockPro IPO Trading",
             "Deposit USDT TRC20 to wallet 0x52908400098527886E0F7030069857D2E4169EE7 or Amazon voucher."),
        ]
        for dname, url, title, vis in demo_caps:
            dom = db.execute(select(Domain).where(Domain.name == dname)).scalar_one_or_none()
            cap = WebsiteCapture(
                domain_id=dom.id if dom else None, requested_url=url, final_url=url,
                http_status=200, title=title, visible_text=vis,
                text_sha256=hashlib.sha256(vis.encode()).hexdigest(),
                status="DONE", worker_version="demo-synthetic-1.0", requested_by=users["OFFICER"].id,
            )
            db.add(cap)
            db.flush()
            for pf in extract_payment_findings(vis):
                db.add(PaymentFinding(capture_id=cap.id, method=pf["method"], value=pf["value"], context=pf["context"]))
        db.commit()
        print("Seeded 3 synthetic website captures + extracted payment findings")

    # Seed synthetic domain intelligence (with shared IP to demonstrate shared-infrastructure linking)
    if not db.execute(select(DomainIntelligence)).first():
        dom_specs = [
            ("dailytask-earn.online", [("dns_a", "198.51.100.42", "OK"), ("tls_issuer", "Let's Encrypt", "OK"), ("registrar", "NameCheap Inc. (Demo)", "OK")]),
            ("quick-loan-approve.xyz", [("dns_a", "198.51.100.42", "OK"), ("tls_issuer", "ZeroSSL", "OK"), ("registrar", "Privacy Protected", "NOT_AVAILABLE")]),
            ("stockpro-trading.top", [("dns_a", "203.0.113.77", "OK"), ("tls_issuer", "Let's Encrypt", "OK"), ("registrar", "Unknown Registrar", "NOT_AVAILABLE")]),
            ("tnebillpay-update.in", [("dns_a", "203.0.113.88", "OK"), ("tls_issuer", "Let's Encrypt", "OK"), ("registrar", "Demo Registrar", "OK")]),
        ]
        for dname, fields in dom_specs:
            dom = db.execute(select(Domain).where(Domain.name == dname)).scalar_one_or_none()
            if dom:
                for f, val, st in fields:
                    db.add(DomainIntelligence(domain_id=dom.id, field=f, value=val, source="demo-synthetic-intel", status=st, confidence="HIGH"))
        db.commit()

    # Seed synthetic Risk Assessments (PAYMENT + WEBSITE across CRITICAL/HIGH/MEDIUM/LOW/NOT_ASSESSED)
    if not db.execute(select(RiskAssessment)).first():
        demo_scores = [
            ("DOMAIN", "quick-loan-approve.xyz", "PAYMENT", {
                "PAY-01": {"status": "OBSERVED", "confidence": "HIGH"},
                "PAY-02": {"status": "OBSERVED", "confidence": "HIGH"},
                "PAY-04": {"status": "OBSERVED", "confidence": "MEDIUM"},
                "PAY-16": {"status": "OBSERVED", "confidence": "HIGH"},
            }),
            ("DOMAIN", "stockpro-trading.top", "PAYMENT", {
                "PAY-11": {"status": "OBSERVED", "confidence": "HIGH"},
                "PAY-12": {"status": "OBSERVED", "confidence": "MEDIUM"},
                "PAY-07": {"status": "POSSIBLE", "confidence": "LOW"},
            }),
            ("DOMAIN", "tnebillpay-update.in", "WEBSITE", {
                "WEB-01": {"status": "OBSERVED", "confidence": "HIGH"},
                "WEB-02": {"status": "OBSERVED", "confidence": "HIGH"},
                "WEB-03": {"status": "OBSERVED", "confidence": "HIGH"},
                "WEB-06": {"status": "OBSERVED", "confidence": "HIGH"},
                "WEB-07": {"status": "OBSERVED", "confidence": "MEDIUM"},
            }),
            ("DOMAIN", "dailytask-earn.online", "WEBSITE", {
                "WEB-02": {"status": "OBSERVED", "confidence": "HIGH"},
                "WEB-08": {"status": "OBSERVED", "confidence": "MEDIUM"},
                "WEB-04": {"status": "NOT_ESTABLISHED", "confidence": "LOW"},
                "WEB-06": {"status": "NOT_ESTABLISHED", "confidence": "LOW"},
            }),
            ("DOMAIN", "mega-deals-mart.shop", "PAYMENT", {}),  # demonstrates NOT_ASSESSED
        ]
        for ttype, tref, stype, obs in demo_scores:
            res = assess(stype, obs)
            flags = res.pop("flags")
            res.pop("thresholds_note")
            ra = RiskAssessment(target_type=ttype, target_ref=tref, assessed_by=users["ANALYST"].id, **res)
            ra.flags = [RiskAssessmentFlag(**f.__dict__) for f in flags]
            db.add(ra)
        db.commit()

    # Seed Classification Recommendations (pending queue + verified history) & Draft Notices (PDF + DOCX)
    if not db.execute(select(HumanVerification)).first():
        inds = db.execute(select(Indicator).where(Indicator.type.in_(["DOMAIN", "URL", "UPI"])).limit(7)).scalars().all()
        recs: list[ClassificationRecommendation] = []
        for ind in inds:
            narr = list({o.complaint.narrative for o in ind.occurrences if o.complaint}) or [f"Reported indicator {ind.normalised_value}"]
            r = recommend(narr, ind.intel_status, ind.type)
            rec = ClassificationRecommendation(
                target_type="INDICATOR", target_ref=ind.normalised_value, indicator_id=ind.id,
                model_name=CLS_MODEL[0], model_version=CLS_MODEL[1], requested_by=users["OFFICER"].id, **r,
            )
            db.add(rec)
            ind.review_status = "PENDING_REVIEW"
            recs.append(rec)
        db.flush()

        # Verify first 3 so Human Verification history & Draft Notices are populated, leaving 4 in Pending Queue
        actions = [
            ("ACCEPT", None, "Confirmed against multiple synthetic NCRP complaints and blacklist indicator."),
            ("MODIFY_CATEGORY", "PHISHING", "Modified to PHISHING based on credential/OTP capture narrative."),
            ("BENIGN_FALSE_POSITIVE", "BENIGN", "Marked benign after analyst review — insufficient fraud evidence."),
        ]
        confirmed_hvs: list[HumanVerification] = []
        for rec, (act, mod_cat, rem) in zip(recs[:3], actions):
            final = rec.category if act == "ACCEPT" else mod_cat
            hv = HumanVerification(
                recommendation_id=rec.id, reviewer_id=users["ANALYST"].id, ai_category=rec.category,
                action=act, final_category=final, remarks=rem,
            )
            db.add(hv)
            rec.review_state = "REVIEWED"
            ind = db.get(Indicator, rec.indicator_id) if rec.indicator_id else None
            if ind:
                ind.review_status = "CONFIRMED" if act in ("ACCEPT", "MODIFY_CATEGORY") else "BENIGN_FALSE_POSITIVE"
            db.flush()
            if act in ("ACCEPT", "MODIFY_CATEGORY"):
                confirmed_hvs.append(hv)
        db.commit()

        # Generate watermarked PDF + DOCX draft notices for confirmed verifications
        if not db.execute(select(GeneratedNotice)).first():
            for hv in confirmed_hvs:
                generate_draft(db, users["SUPERVISOR"], hv.id)

    # Seed Monitoring Targets, Snapshot Diffs & Alerts
    if not db.execute(select(Alert)).first():
        watch_names = ["quick-loan-approve.xyz", "tnebillpay-update.in", "dailytask-earn.online"]
        for idx, dname in enumerate(watch_names):
            dom = db.execute(select(Domain).where(Domain.name == dname)).scalar_one_or_none()
            if not dom:
                continue
            mt = MonitoringTarget(domain_id=dom.id, schedule_cron="0 6 * * *", active=True, added_by=users["ANALYST"].id)
            db.add(mt)
            db.flush()
            r1 = MonitorRun(target_id=mt.id, status="COMPLETED",
                            snapshot={"ip": f"198.51.100.{40 + idx}", "payment_id": f"old{idx}@ybl", "availability": "UP"})
            db.add(r1)
            db.flush()
            if idx < 2:
                r2 = MonitorRun(target_id=mt.id, status="COMPLETED",
                                snapshot={"ip": f"203.0.113.{90 + idx}", "payment_id": f"new{idx}@okaxis", "availability": "UP"})
                db.add(r2)
                db.flush()
                db.add(MonitorChange(run_id=r2.id, field="payment_id", old_value=f"old{idx}@ybl", new_value=f"new{idx}@okaxis"))
                db.add(MonitorChange(run_id=r2.id, field="ip", old_value=f"198.51.100.{40 + idx}", new_value=f"203.0.113.{90 + idx}"))
                db.add(Alert(severity="HIGH" if idx == 0 else "MEDIUM",
                             message=f"Domain {dname} changed: payment_id, ip", ref=r2.id,
                             acknowledged_by=users["ANALYST"].id if idx == 1 else None))
        db.commit()

    db.close()


if __name__ == "__main__":
    main()
