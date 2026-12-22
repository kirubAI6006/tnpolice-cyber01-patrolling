"""Domain & infrastructure enrichment (Phase 7). Feature-flagged; never fabricates missing data."""
import socket, ssl

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Domain, DomainIntelligence, User
from app.services import audit


def enrich_domain(db: Session, user: User, domain: Domain) -> list[DomainIntelligence]:
    """Collects DNS A/AAAA and TLS issuer when EXTERNAL_NETWORK_ENABLED=true; else records NOT_QUERIED."""
    s = get_settings()
    rows: list[DomainIntelligence] = []
    if not s.external_network:
        for field in ("dns_a", "tls_issuer", "registrar"):
            r = DomainIntelligence(domain_id=domain.id, field=field, value=None,
                                   source="local-policy", status="NOT_QUERIED", confidence="HIGH")
            db.add(r)
            rows.append(r)
        audit.record(db, user, "DOMAIN_ENRICHMENT_SKIPPED", "domain", domain.id, {"reason": "NOT_RUN_OFFLINE"})
        db.commit()
        return rows

    # DNS A / AAAA
    try:
        ips = sorted({info[4][0] for info in socket.getaddrinfo(domain.punycode, 443, proto=socket.IPPROTO_TCP)})
        rows.append(DomainIntelligence(domain_id=domain.id, field="dns_a", value=", ".join(ips),
                                       source="system-dns", status="OK" if ips else "NOT_AVAILABLE", confidence="HIGH"))
    except socket.gaierror:
        rows.append(DomainIntelligence(domain_id=domain.id, field="dns_a", value=None,
                                       source="system-dns", status="SOURCE_ERROR", confidence="LOW"))

    # TLS certificate issuer (read-only handshake)
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain.punycode, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain.punycode) as ssock:
                cert = ssock.getpeercert() or {}
                issuer = dict(x[0] for x in cert.get("issuer", ())).get("organizationName")
                rows.append(DomainIntelligence(domain_id=domain.id, field="tls_issuer", value=issuer,
                                               source="tls-handshake", status="OK" if issuer else "NOT_AVAILABLE",
                                               confidence="HIGH"))
    except Exception:
        rows.append(DomainIntelligence(domain_id=domain.id, field="tls_issuer", value=None,
                                       source="tls-handshake", status="SOURCE_ERROR", confidence="LOW"))

    # Registrar / WHOIS requires configured authorised adapter
    rows.append(DomainIntelligence(domain_id=domain.id, field="registrar", value=None,
                                   source="whois-adapter", status="NOT_AVAILABLE", confidence="LOW"))
    for r in rows:
        db.add(r)
    audit.record(db, user, "DOMAIN_ENRICHED", "domain", domain.id, {"records": len(rows)})
    db.commit()
    return rows
