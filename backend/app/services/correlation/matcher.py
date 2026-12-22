"""Correlate indicator vs local intel DB. Fuzzy = possible relationship only."""
from difflib import SequenceMatcher

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import CorrelationMatch, Domain, DomainIntelligence, Indicator, IntelligenceSource, IntelRecord

try:
    from rapidfuzz.fuzz import ratio as _ratio
except ImportError:  # optional dep
    def _ratio(a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio() * 100

HOMOGLYPHS = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "@": "a"})
FUZZY_MIN = 85.0
PRIORITY = ["BLACKLISTED_CONFIRMED", "PREVIOUSLY_ACTIONED", "REPORTED", "SUSPECTED", "WHITELISTED"]

# Curated protected Indian/TN government & banking portals for typosquatting detection (Blueprint §4 P2.3)
PROTECTED_PORTALS = (
    "tnpolice.gov.in", "tnebnet.org", "tn.gov.in", "eservices.tn.gov.in", "cybercrime.gov.in",
    "onlinesbi.sbi", "sbi.co.in", "hdfcbank.com", "icicibank.com", "uidai.gov.in",
    "incometax.gov.in", "parivahan.gov.in", "epfindia.gov.in",
)


def _label(d: str) -> tuple[str, str]:
    parts = d.split(".")
    return (".".join(parts[:-1]) if len(parts) > 1 else d), parts[-1]


def correlate(db: Session, ind: Indicator) -> list[CorrelationMatch]:
    db.execute(delete(CorrelationMatch).where(CorrelationMatch.indicator_id == ind.id))
    v = ind.normalised_value
    types = [ind.type] + (["DOMAIN", "URL"] if ind.type in ("DOMAIN", "URL") else [])
    rows = db.execute(select(IntelRecord, IntelligenceSource).join(IntelligenceSource)
                      .where(IntelRecord.type.in_(types), IntelligenceSource.enabled.is_(True))).all()
    host = v.split("/")[0]
    out: list[CorrelationMatch] = []
    for rec, src in rows:
        rv = rec.value.lower()
        mt, sim, reason = None, None, ""
        if rv == v:
            mt, reason = "EXACT", "Identical normalised value"
        elif ind.type in ("DOMAIN", "URL") and rv == host:
            mt, reason = "NORMALISED_DOMAIN", "URL host equals listed domain"
        elif ind.type in ("DOMAIN", "URL"):
            (a, at), (b, bt) = _label(host), _label(rv)
            if a == b and at != bt:
                mt, sim, reason = "TLD_VARIATION", 100.0, f"Same label, different TLD (.{at} vs .{bt})"
            elif host.translate(HOMOGLYPHS) == rv.translate(HOMOGLYPHS):
                mt, sim, reason = "HOMOGLYPH", 95.0, "Matches after common character substitution"
            else:
                r = _ratio(host, rv)
                if r >= FUZZY_MIN:
                    mt, sim, reason = "TYPO_SIMILARITY", round(r, 1), f"String similarity {r:.0f}% — possible look-alike, not confirmed"
        if mt:
            m = CorrelationMatch(indicator_id=ind.id, match_type=mt, matched_value=rec.value,
                                 matched_status=rec.status, source_name=src.name, source_date=rec.source_date,
                                 reliability=src.reliability, similarity=sim, reason=reason)
            db.add(m)
            out.append(m)

    # Protected brand / government portal look-alike check (possible impersonation indicator only)
    if ind.type in ("DOMAIN", "URL") and host not in PROTECTED_PORTALS:
        host_lbl, _ = _label(host)
        for portal in PROTECTED_PORTALS:
            p_lbl, _ = _label(portal)
            r = _ratio(host_lbl, p_lbl)
            if r >= 72.0 or (len(p_lbl) >= 4 and p_lbl in host_lbl and host != portal):
                m = CorrelationMatch(
                    indicator_id=ind.id, match_type="PROTECTED_PORTAL_LOOKALIKE", matched_value=portal,
                    matched_status="SUSPECTED", source_name="Protected Portals Watchlist", source_date=None,
                    reliability="HIGH", similarity=round(r, 1),
                    reason=f"Possible look-alike of protected portal {portal} ({r:.0f}% label similarity) — requires human review",
                )
                db.add(m)
                out.append(m)
                break
    exact = [m for m in out if m.match_type in ("EXACT", "NORMALISED_DOMAIN")]
    if exact:
        ind.intel_status = min((m.matched_status for m in exact),
                               key=lambda s: PRIORITY.index(s) if s in PRIORITY else 99)
    elif out and ind.intel_status in ("NEW", "UNKNOWN", "NOT_FOUND"):
        ind.intel_status = "SUSPECTED"
    elif not out and ind.intel_status == "NEW":
        ind.intel_status = "NOT_FOUND"
    return out


def shared_infrastructure(db: Session, domain_id: str) -> list[dict]:
    """Find other domains sharing IP, nameserver, or TLS issuer. Possible relationship only — never ownership."""
    fields = ("dns_a", "dns_ns", "tls_issuer")
    mine = db.execute(select(DomainIntelligence).where(
        DomainIntelligence.domain_id == domain_id,
        DomainIntelligence.field.in_(fields),
        DomainIntelligence.status == "OK",
        DomainIntelligence.value.is_not(None),
    )).scalars().all()
    links: list[dict] = []
    for row in mine:
        others = db.execute(select(DomainIntelligence, Domain).join(Domain, Domain.id == DomainIntelligence.domain_id).where(
            DomainIntelligence.field == row.field,
            DomainIntelligence.value == row.value,
            DomainIntelligence.domain_id != domain_id,
            DomainIntelligence.status == "OK",
        )).all()
        for _, other_dom in others:
            links.append({
                "related_domain_id": other_dom.id,
                "related_domain": other_dom.name,
                "shared_field": row.field,
                "shared_value": row.value,
                "note": "Shared infrastructure is a possible technical relationship only, not proof of common ownership.",
            })
    return links
