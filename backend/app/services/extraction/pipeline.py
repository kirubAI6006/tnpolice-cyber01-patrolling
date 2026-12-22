"""Hybrid extraction pipeline (L1 deterministic rules + L3 optional span-validated LLM).
Deduplicates indicators, extracts domains, and records exact source spans without running L1 twice.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Complaint, Domain, Indicator, IndicatorOccurrence
from app.services.extraction.llm import extract_llm
from app.services.extraction.rules import excerpt, extract

FIELDS = ("narrative", "suspect_details")


def _domain_of(ind_type: str, value: str) -> str | None:
    if ind_type == "DOMAIN":
        return value
    if ind_type == "URL":
        host = value.split("/")[0].split("?")[0].split(":")[0]
        return host or None
    return None


def _persist_hit(db: Session, c: Complaint, field: str, text: str, *, ind_type: str, raw: str,
                 normalised: str, start: int, end: int, method: str, confidence: float) -> Indicator:
    ind = db.execute(select(Indicator).where(
        Indicator.type == ind_type, Indicator.normalised_value == normalised
    )).scalar_one_or_none()
    if not ind:
        ind = Indicator(type=ind_type, normalised_value=normalised, occurrence_count=0,
                        review_status="LOW_CONFIDENCE_REVIEW" if (method == "LLM" or confidence < 0.85) else "PENDING")
        db.add(ind)
        db.flush()
    elif ind.intel_status == "NEW":
        ind.intel_status = "PREVIOUSLY_REPORTED"
    ind.occurrence_count += 1
    if confidence < 0.85 and ind.review_status == "PENDING":
        ind.review_status = "LOW_CONFIDENCE_REVIEW"
    db.add(IndicatorOccurrence(
        indicator_id=ind.id, complaint_id=c.id, batch_id=c.batch_id,
        raw_value=raw, source_field=field, start=start, end=end,
        excerpt=excerpt(text, start, end), method=method, confidence=confidence,
    ))
    dname = _domain_of(ind_type, normalised)
    if dname and not db.execute(select(Domain).where(Domain.name == dname)).scalar_one_or_none():
        try:
            puny = dname.encode("idna").decode()
        except UnicodeError:
            puny = dname
        db.add(Domain(name=dname, punycode=puny))
        db.flush()
    return ind


def run_for_complaint(db: Session, c: Complaint) -> tuple[int, set[str]]:
    """Run L1 + optional L3 extraction once per field. Returns (occurrences_created, touched_indicator_ids)."""
    n = 0
    touched: set[str] = set()
    for field in FIELDS:
        text = getattr(c, field) or ""
        if not text:
            continue
        l1_hits = extract(text)
        l1_spans = [(h.start, h.end) for h in l1_hits]
        for h in l1_hits:
            ind = _persist_hit(db, c, field, text, ind_type=h.type, raw=h.raw, normalised=h.normalised,
                               start=h.start, end=h.end, method="RULE", confidence=h.confidence)
            touched.add(ind.id)
            n += 1
        for lh in extract_llm(text):
            if any(lh.start < e and lh.end > s for s, e in l1_spans):
                continue
            ind = _persist_hit(db, c, field, text, ind_type=lh.type, raw=lh.raw, normalised=lh.normalised,
                               start=lh.start, end=lh.end, method="LLM", confidence=lh.confidence)
            touched.add(ind.id)
            n += 1
    return n, touched
