export interface Page<T> { items: T[]; total: number; page: number; page_size: number }
export interface User { id: string; email: string; full_name: string; role_codes: Role[]; is_demo: boolean }
export type Role = "OFFICER" | "ANALYST" | "SUPERVISOR" | "ADMIN";

export interface Batch {
  id: string; filename: string; sha256: string; created_at: string; is_reimport: boolean;
  rows_read: number; rows_accepted: number; rows_duplicate: number; rows_rejected: number;
  warnings: string[]; column_mapping: Record<string, string>; is_demo: boolean;
}
export interface SourceRow { row_number: number; status: string; reason: string | null; raw: Record<string, string> }
export interface Complaint {
  id: string; batch_id: string; ncrp_ack_no: string | null; complaint_date: string | null;
  category: string | null; district: string | null; narrative: string; suspect_details: string;
}
export interface Indicator {
  id: string; type: string; normalised_value: string; intel_status: string; review_status: string;
  occurrence_count: number; created_at: string;
}
export interface Occurrence {
  id: string; indicator_id: string; complaint_id: string; raw_value: string; source_field: string;
  start: number | null; end: number | null; excerpt: string; method: string; confidence: number; created_at: string;
}
export interface ComplaintDetail extends Complaint { occurrences: (Occurrence & { indicator: Indicator })[] }
export interface Match {
  match_type: string; matched_value: string; matched_status: string; source_name: string;
  source_date: string | null; reliability: string; similarity: number | null; reason: string;
}
export interface IndicatorDetail extends Indicator { occurrences: Occurrence[]; matches: Match[] }
export interface Flag {
  rule_code: string; category: string; title: string; weight: number; category_weight: number;
  status: string; triggered: boolean; evidence_ref: string | null; confidence: string | null; explanation: string;
}
export interface Assessment {
  id: string; target_type: string; target_ref: string; score_type: string; triggered_count: number;
  applicable_count: number; weighted_score: number; total_applicable_weight: number; percentage: number | null;
  level: string; ruleset_version: string; ruleset_sha256: string; created_at: string; flags: Flag[];
}
export interface Recommendation {
  id: string; target_ref: string; indicator_id: string | null; category: string; confidence: number;
  features: Record<string, unknown>; explanation: string; contradictory: string[]; missing: string[];
  model_name: string; model_version: string; review_state: string; created_at: string;
}
export interface AuditEvent {
  seq: number; at: string; actor_email: string | null; action: string; entity_type: string | null;
  entity_id: string | null; details: Record<string, unknown>; hash: string;
}
export interface Metrics {
  is_demo: boolean; complaints: number; batches: number; indicators: number; unique_domains: number; urls: number;
  new_indicators: number; previously_reported: number; blacklist_confirmed: number; suspected: number;
  under_monitoring: number; pending_reviews: number; verification_outcomes: Record<string, number>;
  captures_ok: number; captures_failed: number; high_critical: number; alerts_open: number;
  by_type: Record<string, number>; by_status: Record<string, number>;
  recent_activity: { seq: number; at: string; actor: string | null; action: string; entity: string | null }[];
}
