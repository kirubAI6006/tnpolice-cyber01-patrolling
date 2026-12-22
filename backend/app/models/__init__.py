"""All SQLAlchemy models. Portable types only (SQLite now, PostgreSQL later)."""
from datetime import datetime, timezone
import uuid

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def uid() -> str:
    return str(uuid.uuid4())


def now() -> datetime:
    return datetime.now(timezone.utc)


class TS:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


# ---------- auth ----------
class UserRole(Base):
    __tablename__ = "user_roles"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(80))


class User(TS, Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    full_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    roles: Mapped[list[Role]] = relationship(secondary="user_roles", lazy="selectin")

    @property
    def role_codes(self) -> list[str]:
        return [r.code for r in self.roles]


# ---------- ingestion ----------
class EvidenceFile(TS, Base):
    __tablename__ = "evidence_files"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    kind: Mapped[str] = mapped_column(String(32))  # upload|screenshot|text|notice|report
    original_name: Mapped[str | None] = mapped_column(String(255))
    stored_path: Mapped[str] = mapped_column(String(500))
    size_bytes: Mapped[int] = mapped_column(Integer)
    mime: Mapped[str | None] = mapped_column(String(100))
    hash_algo: Mapped[str] = mapped_column(String(16), default="sha256")
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))


class ImportBatch(TS, Base):
    __tablename__ = "import_batches"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    filename: Mapped[str] = mapped_column(String(255))
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    evidence_file_id: Mapped[str] = mapped_column(ForeignKey("evidence_files.id"))
    uploaded_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    is_reimport: Mapped[bool] = mapped_column(Boolean, default=False)
    rows_read: Mapped[int] = mapped_column(Integer, default=0)
    rows_accepted: Mapped[int] = mapped_column(Integer, default=0)
    rows_duplicate: Mapped[int] = mapped_column(Integer, default=0)
    rows_rejected: Mapped[int] = mapped_column(Integer, default=0)
    warnings: Mapped[list] = mapped_column(JSON, default=list)
    column_mapping: Mapped[dict] = mapped_column(JSON, default=dict)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class ComplaintSourceRow(TS, Base):
    __tablename__ = "complaint_source_rows"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    batch_id: Mapped[str] = mapped_column(ForeignKey("import_batches.id", ondelete="CASCADE"), index=True)
    row_number: Mapped[int] = mapped_column(Integer)
    raw: Mapped[dict] = mapped_column(JSON)
    fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[str] = mapped_column(String(16))  # ACCEPTED|DUPLICATE|REJECTED
    reason: Mapped[str | None] = mapped_column(String(255))


class Complaint(TS, Base):
    __tablename__ = "complaints"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    batch_id: Mapped[str] = mapped_column(ForeignKey("import_batches.id", ondelete="CASCADE"), index=True)
    source_row_id: Mapped[str] = mapped_column(ForeignKey("complaint_source_rows.id"))
    ncrp_ack_no: Mapped[str | None] = mapped_column(String(64), index=True)
    complaint_date: Mapped[str | None] = mapped_column(String(32))
    category: Mapped[str | None] = mapped_column(String(120))
    district: Mapped[str | None] = mapped_column(String(120))
    narrative: Mapped[str] = mapped_column(Text, default="")
    suspect_details: Mapped[str] = mapped_column(Text, default="")
    occurrences: Mapped[list["IndicatorOccurrence"]] = relationship(back_populates="complaint", lazy="selectin")


# ---------- indicators & intel ----------
class Indicator(TS, Base):
    __tablename__ = "indicators"
    __table_args__ = (UniqueConstraint("type", "normalised_value"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    type: Mapped[str] = mapped_column(String(32), index=True)
    normalised_value: Mapped[str] = mapped_column(String(500))
    intel_status: Mapped[str] = mapped_column(String(32), default="NEW")
    review_status: Mapped[str] = mapped_column(String(32), default="PENDING")
    occurrence_count: Mapped[int] = mapped_column(Integer, default=0)
    occurrences: Mapped[list["IndicatorOccurrence"]] = relationship(back_populates="indicator", lazy="selectin")


class IndicatorOccurrence(TS, Base):
    __tablename__ = "indicator_occurrences"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    indicator_id: Mapped[str] = mapped_column(ForeignKey("indicators.id", ondelete="CASCADE"), index=True)
    complaint_id: Mapped[str] = mapped_column(ForeignKey("complaints.id", ondelete="CASCADE"), index=True)
    batch_id: Mapped[str] = mapped_column(ForeignKey("import_batches.id", ondelete="CASCADE"))
    raw_value: Mapped[str] = mapped_column(String(500))
    source_field: Mapped[str] = mapped_column(String(64))
    start: Mapped[int | None] = mapped_column(Integer)
    end: Mapped[int | None] = mapped_column(Integer)
    excerpt: Mapped[str] = mapped_column(String(400))
    method: Mapped[str] = mapped_column(String(32))  # RULE|NLP|LLM
    confidence: Mapped[float] = mapped_column(Float)
    indicator: Mapped[Indicator] = relationship(back_populates="occurrences", lazy="joined")
    complaint: Mapped[Complaint] = relationship(back_populates="occurrences")


class IntelligenceSource(TS, Base):
    __tablename__ = "intelligence_sources"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(32))  # BLACKLIST|WHITELIST|INTERNAL
    reliability: Mapped[str] = mapped_column(String(16), default="MEDIUM")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class IntelRecord(TS, Base):
    """Entries in local intelligence DB (blacklist/whitelist values)."""
    __tablename__ = "intel_records"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    source_id: Mapped[str] = mapped_column(ForeignKey("intelligence_sources.id"))
    type: Mapped[str] = mapped_column(String(32), index=True)
    value: Mapped[str] = mapped_column(String(500), index=True)
    status: Mapped[str] = mapped_column(String(32))
    source_date: Mapped[str | None] = mapped_column(String(32))


class CorrelationMatch(TS, Base):
    __tablename__ = "correlation_matches"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    indicator_id: Mapped[str] = mapped_column(ForeignKey("indicators.id", ondelete="CASCADE"), index=True)
    match_type: Mapped[str] = mapped_column(String(32))
    matched_value: Mapped[str] = mapped_column(String(500))
    matched_status: Mapped[str] = mapped_column(String(32))
    source_name: Mapped[str] = mapped_column(String(120))
    source_date: Mapped[str | None] = mapped_column(String(32))
    reliability: Mapped[str] = mapped_column(String(16))
    similarity: Mapped[float | None] = mapped_column(Float)
    reason: Mapped[str] = mapped_column(String(300))


class Domain(TS, Base):
    __tablename__ = "domains"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(253), unique=True)
    punycode: Mapped[str] = mapped_column(String(253))
    intel_status: Mapped[str] = mapped_column(String(32), default="UNKNOWN")


class DomainIntelligence(TS, Base):
    __tablename__ = "domain_intelligence"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    domain_id: Mapped[str] = mapped_column(ForeignKey("domains.id", ondelete="CASCADE"), index=True)
    field: Mapped[str] = mapped_column(String(64))
    value: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(32))  # OK|NOT_AVAILABLE|NOT_QUERIED|SOURCE_ERROR|UNKNOWN
    confidence: Mapped[str] = mapped_column(String(16), default="MEDIUM")


# ---------- capture & payment ----------
class WebsiteCapture(TS, Base):
    __tablename__ = "website_captures"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    domain_id: Mapped[str | None] = mapped_column(ForeignKey("domains.id"))
    requested_url: Mapped[str] = mapped_column(String(2000))
    final_url: Mapped[str | None] = mapped_column(String(2000))
    http_status: Mapped[int | None] = mapped_column(Integer)
    title: Mapped[str | None] = mapped_column(String(500))
    visible_text: Mapped[str | None] = mapped_column(Text)
    text_sha256: Mapped[str | None] = mapped_column(String(64))
    screenshot_file_id: Mapped[str | None] = mapped_column(ForeignKey("evidence_files.id"))
    screenshot_sha256: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32))  # QUEUED|DONE|FAILED
    failure_code: Mapped[str | None] = mapped_column(String(48))
    worker_version: Mapped[str | None] = mapped_column(String(32))
    requested_by: Mapped[str] = mapped_column(ForeignKey("users.id"))


class CaptureRedirect(Base):
    __tablename__ = "capture_redirects"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    capture_id: Mapped[str] = mapped_column(ForeignKey("website_captures.id", ondelete="CASCADE"))
    seq: Mapped[int] = mapped_column(Integer)
    url: Mapped[str] = mapped_column(String(2000))
    status: Mapped[int | None] = mapped_column(Integer)


class PaymentFinding(TS, Base):
    __tablename__ = "payment_findings"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    capture_id: Mapped[str] = mapped_column(ForeignKey("website_captures.id", ondelete="CASCADE"))
    method: Mapped[str] = mapped_column(String(48))
    value: Mapped[str | None] = mapped_column(String(500))
    context: Mapped[str | None] = mapped_column(String(500))


# ---------- scoring / classification / verification ----------
class RedFlagRule(TS, Base):
    __tablename__ = "red_flag_rules"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    config_version_id: Mapped[str] = mapped_column(ForeignKey("scoring_config_versions.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(32))
    category: Mapped[str] = mapped_column(String(64))
    weight: Mapped[float] = mapped_column(Float)
    title: Mapped[str] = mapped_column(String(200))
    definition: Mapped[dict] = mapped_column(JSON, default=dict)


class ScoringConfigVersion(TS, Base):
    __tablename__ = "scoring_config_versions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    score_type: Mapped[str] = mapped_column(String(16))
    version: Mapped[str] = mapped_column(String(32))
    yaml_sha256: Mapped[str] = mapped_column(String(64))
    approved_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class RiskAssessment(TS, Base):
    __tablename__ = "risk_assessments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    target_type: Mapped[str] = mapped_column(String(32))
    target_ref: Mapped[str] = mapped_column(String(500), index=True)
    score_type: Mapped[str] = mapped_column(String(16))  # PAYMENT|WEBSITE
    triggered_count: Mapped[int] = mapped_column(Integer)
    applicable_count: Mapped[int] = mapped_column(Integer)
    weighted_score: Mapped[float] = mapped_column(Float)
    total_applicable_weight: Mapped[float] = mapped_column(Float)
    percentage: Mapped[float | None] = mapped_column(Float)
    level: Mapped[str] = mapped_column(String(16))
    ruleset_version: Mapped[str] = mapped_column(String(32))
    ruleset_sha256: Mapped[str] = mapped_column(String(64))
    assessed_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    flags: Mapped[list["RiskAssessmentFlag"]] = relationship(lazy="selectin", cascade="all, delete-orphan")


class RiskAssessmentFlag(Base):
    __tablename__ = "risk_assessment_flags"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    assessment_id: Mapped[str] = mapped_column(ForeignKey("risk_assessments.id", ondelete="CASCADE"), index=True)
    rule_code: Mapped[str] = mapped_column(String(32))
    category: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(200))
    weight: Mapped[float] = mapped_column(Float)
    category_weight: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32))
    triggered: Mapped[bool] = mapped_column(Boolean)
    evidence_ref: Mapped[str | None] = mapped_column(String(300))
    confidence: Mapped[str | None] = mapped_column(String(16))
    explanation: Mapped[str] = mapped_column(String(500))


class ClassificationRecommendation(TS, Base):
    __tablename__ = "classification_recommendations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    target_type: Mapped[str] = mapped_column(String(32))
    target_ref: Mapped[str] = mapped_column(String(500))
    indicator_id: Mapped[str | None] = mapped_column(ForeignKey("indicators.id"))
    category: Mapped[str] = mapped_column(String(64))
    confidence: Mapped[float] = mapped_column(Float)
    features: Mapped[dict] = mapped_column(JSON, default=dict)
    explanation: Mapped[str] = mapped_column(Text)
    contradictory: Mapped[list] = mapped_column(JSON, default=list)
    missing: Mapped[list] = mapped_column(JSON, default=list)
    model_name: Mapped[str] = mapped_column(String(64))
    model_version: Mapped[str] = mapped_column(String(32))
    prompt_version: Mapped[str | None] = mapped_column(String(32))
    review_state: Mapped[str] = mapped_column(String(32), default="PENDING_REVIEW")
    requested_by: Mapped[str] = mapped_column(ForeignKey("users.id"))


class HumanVerification(TS, Base):
    __tablename__ = "human_verifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    recommendation_id: Mapped[str] = mapped_column(ForeignKey("classification_recommendations.id"), index=True)
    reviewer_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    ai_category: Mapped[str | None] = mapped_column(String(64))
    action: Mapped[str] = mapped_column(String(40))
    final_category: Mapped[str | None] = mapped_column(String(64))
    remarks: Mapped[str] = mapped_column(Text)
    evidence_refs: Mapped[list] = mapped_column(JSON, default=list)
    requires_supervisor: Mapped[bool] = mapped_column(Boolean, default=False)


# ---------- notices ----------
class NoticeTemplate(TS, Base):
    __tablename__ = "notice_templates"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    category: Mapped[str] = mapped_column(String(64))
    version: Mapped[str] = mapped_column(String(16))
    body: Mapped[str] = mapped_column(Text)


class GeneratedNotice(TS, Base):
    __tablename__ = "generated_notices"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    verification_id: Mapped[str] = mapped_column(ForeignKey("human_verifications.id"))
    template_id: Mapped[str] = mapped_column(ForeignKey("notice_templates.id"))
    evidence_file_id: Mapped[str] = mapped_column(ForeignKey("evidence_files.id"))
    docx_file_id: Mapped[str | None] = mapped_column(ForeignKey("evidence_files.id"))
    pdf_sha256: Mapped[str | None] = mapped_column(String(64))
    docx_sha256: Mapped[str | None] = mapped_column(String(64))
    version: Mapped[int] = mapped_column(Integer, default=1)
    generated_by: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(32), default="DRAFT")


# ---------- monitoring ----------
class MonitoringTarget(TS, Base):
    __tablename__ = "monitoring_targets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    domain_id: Mapped[str] = mapped_column(ForeignKey("domains.id"))
    schedule_cron: Mapped[str] = mapped_column(String(64), default="0 6 * * *")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    added_by: Mapped[str] = mapped_column(ForeignKey("users.id"))


class MonitorRun(TS, Base):
    __tablename__ = "monitor_runs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    target_id: Mapped[str] = mapped_column(ForeignKey("monitoring_targets.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(32))
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)


class MonitorChange(TS, Base):
    __tablename__ = "monitor_changes"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    run_id: Mapped[str] = mapped_column(ForeignKey("monitor_runs.id", ondelete="CASCADE"))
    field: Mapped[str] = mapped_column(String(64))
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)


class Alert(TS, Base):
    __tablename__ = "alerts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    severity: Mapped[str] = mapped_column(String(16))
    message: Mapped[str] = mapped_column(String(500))
    ref: Mapped[str | None] = mapped_column(String(200))
    acknowledged_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))


# ---------- governance ----------
class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (Index("ix_audit_seq", "seq", unique=True),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    seq: Mapped[int] = mapped_column(Integer)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    actor_id: Mapped[str | None] = mapped_column(String(36))
    actor_email: Mapped[str | None] = mapped_column(String(255))
    action: Mapped[str] = mapped_column(String(64))
    entity_type: Mapped[str | None] = mapped_column(String(64))
    entity_id: Mapped[str | None] = mapped_column(String(64))
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    prev_hash: Mapped[str] = mapped_column(String(64))
    hash: Mapped[str] = mapped_column(String(64))


class ApplicationSetting(Base):
    __tablename__ = "application_settings"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON)
    updated_by: Mapped[str | None] = mapped_column(String(36))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ModelRegistry(TS, Base):
    __tablename__ = "model_registry"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(64))
    version: Mapped[str] = mapped_column(String(32))
    kind: Mapped[str] = mapped_column(String(16))
    prompt_version: Mapped[str | None] = mapped_column(String(32))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
