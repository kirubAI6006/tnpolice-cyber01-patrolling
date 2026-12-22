from datetime import datetime
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int


class LoginIn(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=200)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(ORM):
    id: str
    email: str
    full_name: str
    role_codes: list[str]
    is_demo: bool


class BatchOut(ORM):
    id: str
    filename: str
    sha256: str
    created_at: datetime
    is_reimport: bool
    rows_read: int
    rows_accepted: int
    rows_duplicate: int
    rows_rejected: int
    warnings: list
    column_mapping: dict
    is_demo: bool


class SourceRowOut(ORM):
    row_number: int
    status: str
    reason: str | None
    raw: dict


class ComplaintOut(ORM):
    id: str
    batch_id: str
    ncrp_ack_no: str | None
    complaint_date: str | None
    category: str | None
    district: str | None
    narrative: str
    suspect_details: str


class OccurrenceOut(ORM):
    id: str
    indicator_id: str
    complaint_id: str
    raw_value: str
    source_field: str
    start: int | None
    end: int | None
    excerpt: str
    method: str
    confidence: float
    created_at: datetime


class IndicatorOut(ORM):
    id: str
    type: str
    normalised_value: str
    intel_status: str
    review_status: str
    occurrence_count: int
    created_at: datetime


class OccWithIndicator(OccurrenceOut):
    indicator: IndicatorOut


class ComplaintDetail(ComplaintOut):
    occurrences: list[OccWithIndicator]


class MatchOut(ORM):
    match_type: str
    matched_value: str
    matched_status: str
    source_name: str
    source_date: str | None
    reliability: str
    similarity: float | None
    reason: str


class IndicatorDetail(IndicatorOut):
    occurrences: list[OccurrenceOut]
    matches: list[MatchOut] = []


class DomainOut(ORM):
    id: str
    name: str
    punycode: str
    intel_status: str
    created_at: datetime


ObsStatus = Literal["OBSERVED", "POSSIBLE", "REQUIRES_VERIFICATION", "NOT_ESTABLISHED", "NOT_APPLICABLE"]


class Observation(BaseModel):
    status: ObsStatus
    evidence_ref: str | None = Field(default=None, max_length=300)
    confidence: Literal["LOW", "MEDIUM", "HIGH"] | None = None
    note: str | None = Field(default=None, max_length=500)


class AssessIn(BaseModel):
    target_type: Literal["DOMAIN", "URL", "INDICATOR"]
    target_ref: str = Field(max_length=500)
    score_type: Literal["PAYMENT", "WEBSITE"]
    observations: dict[str, Observation]


class FlagOut(ORM):
    rule_code: str
    category: str
    title: str
    weight: float
    category_weight: float
    status: str
    triggered: bool
    evidence_ref: str | None
    confidence: str | None
    explanation: str


class AssessmentOut(ORM):
    id: str
    target_type: str
    target_ref: str
    score_type: str
    triggered_count: int
    applicable_count: int
    weighted_score: float
    total_applicable_weight: float
    percentage: float | None
    level: str
    ruleset_version: str
    ruleset_sha256: str
    created_at: datetime
    flags: list[FlagOut]


class ClassifyIn(BaseModel):
    indicator_id: str


class RecommendationOut(ORM):
    id: str
    target_type: str
    target_ref: str
    indicator_id: str | None
    category: str
    confidence: float
    features: dict
    explanation: str
    contradictory: list
    missing: list
    model_name: str
    model_version: str
    prompt_version: str | None
    review_state: str
    created_at: datetime


VerifyAction = Literal["ACCEPT", "REJECT", "MODIFY_CATEGORY", "REQUIRES_FURTHER_EXAMINATION", "BENIGN_FALSE_POSITIVE"]


class VerifyIn(BaseModel):
    recommendation_id: str
    action: VerifyAction
    final_category: str | None = None
    remarks: str = Field(min_length=3, max_length=4000)
    evidence_refs: list[str] = Field(default_factory=list, max_length=50)


class VerificationOut(ORM):
    id: str
    recommendation_id: str
    reviewer_id: str
    action: str
    final_category: str | None
    remarks: str
    created_at: datetime


class CaptureIn(BaseModel):
    url: str = Field(max_length=2000)


class CaptureOut(ORM):
    id: str
    requested_url: str
    final_url: str | None
    title: str | None = None
    visible_text: str | None = None
    text_sha256: str | None = None
    status: str
    failure_code: str | None
    http_status: int | None
    screenshot_file_id: str | None = None
    screenshot_sha256: str | None
    worker_version: str | None = None
    created_at: datetime


class AuditOut(ORM):
    seq: int
    at: datetime
    actor_email: str | None
    action: str
    entity_type: str | None
    entity_id: str | None
    details: dict
    hash: str


class PaymentFindingIn(BaseModel):
    capture_id: str
    method: str = Field(max_length=48)
    value: str | None = Field(default=None, max_length=500)
    context: str | None = Field(default=None, max_length=500)


class PaymentFindingOut(ORM):
    id: str
    capture_id: str
    method: str
    value: str | None
    context: str | None
    created_at: datetime


class NoticeIn(BaseModel):
    verification_id: str


class NoticeOut(ORM):
    id: str
    verification_id: str
    template_id: str
    evidence_file_id: str
    docx_file_id: str | None = None
    pdf_sha256: str | None = None
    docx_sha256: str | None = None
    version: int = 1
    generated_by: str
    status: str
    created_at: datetime


class MonitorTargetIn(BaseModel):
    domain_id: str
    schedule_cron: str = Field(default="0 6 * * *", max_length=64)


class MonitorRunIn(BaseModel):
    snapshot: dict[str, str] | None = None


class MonitorTargetOut(ORM):
    id: str
    domain_id: str
    schedule_cron: str
    active: bool
    created_at: datetime


class RuleWeightsIn(BaseModel):
    version: str = Field(min_length=3, max_length=32)
    weights: dict[str, float]


class IntelRecordIn(BaseModel):
    type: str = Field(max_length=32)
    value: str = Field(min_length=2, max_length=500)
    status: Literal["BLACKLISTED_CONFIRMED", "REPORTED", "SUSPECTED", "PREVIOUSLY_ACTIONED", "WHITELISTED"]
    source_name: str = Field(default="Internal TN Police List", max_length=120)

