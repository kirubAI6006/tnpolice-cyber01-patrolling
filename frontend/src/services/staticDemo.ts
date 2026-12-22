/**
 * Static GitHub Pages preview adapter — active ONLY when VITE_STATIC_DEMO=true.
 * Real local/production deployments always talk to FastAPI /api/v1.
 */
import type { Role, User } from "@/types";

const SESSION_KEY = "cpdi.static.role";
const NOW = "2026-12-21T13:30:00Z";

const USERS: Record<string, User> = {
  "officer@demo.local": { id: "u-off", email: "officer@demo.local", full_name: "Demo Cyber Patrolling Officer", role_codes: ["OFFICER"], is_demo: true },
  "analyst@demo.local": { id: "u-ana", email: "analyst@demo.local", full_name: "Demo Analyst / Reviewer", role_codes: ["ANALYST"], is_demo: true },
  "supervisor@demo.local": { id: "u-sup", email: "supervisor@demo.local", full_name: "Demo Supervisor / Nodal Officer", role_codes: ["SUPERVISOR"], is_demo: true },
  "admin@demo.local": { id: "u-adm", email: "admin@demo.local", full_name: "Demo System Administrator", role_codes: ["ADMIN", "ANALYST", "SUPERVISOR", "OFFICER"] as Role[], is_demo: true },
};

const BATCHES = [
  { id: "b-150", filename: "ncrp_synthetic_150.xlsx", sha256: "8f4b2c1a9d0e7f3c6a5b4e2d1f0a9c8b7e6d5a4f3c2b1a0e9d8c7b6a5f4e3d2c", created_at: NOW, is_reimport: false, rows_read: 150, rows_accepted: 140, rows_duplicate: 6, rows_rejected: 4, warnings: [], column_mapping: { narrative: "Crime Additional Information", suspect_details: "Suspect Details" }, is_demo: true },
  { id: "b-008", filename: "ncrp_sample.csv", sha256: "2a9e4d1c7b8f0a3e5c6d9b1a4f7e2c8d0a1b3c5d7e9f1a2b3c4d5e6f7a8b9c0d", created_at: NOW, is_reimport: false, rows_read: 8, rows_accepted: 6, rows_duplicate: 1, rows_rejected: 1, warnings: [], column_mapping: { narrative: "Crime Additional Information" }, is_demo: true },
];

const COMPLAINTS = [
  { id: "c-1", batch_id: "b-150", ncrp_ack_no: "SYN-TN-2026-0001", complaint_date: "2026-11-02", category: "Online Financial Fraud", district: "Chennai", narrative: "Part-time job task scam. Joined Telegram t.me/dailytaskearn_hr and registered at hxxps://dailytask-earn[.]online/register. Paid Rs 5000 to UPI task.pay01@okaxis.", suspect_details: "Mobile 98765 43210" },
  { id: "c-2", batch_id: "b-150", ncrp_ack_no: "SYN-TN-2026-0002", complaint_date: "2026-11-03", category: "Online Financial Fraud", district: "Coimbatore", narrative: "Electricity bill disconnect SMS. Indha link click pannen tnebillpay-update.in/pay asked card details and OTP. Lost Rs 12400.", suspect_details: "Called from +91 98765 00011" },
  { id: "c-3", batch_id: "b-150", ncrp_ack_no: "SYN-TN-2026-0003", complaint_date: "2026-11-04", category: "Online Financial Fraud", district: "Madurai", narrative: "Investment group on WhatsApp chat.whatsapp.com/AbCdEfGhIjKlMn promised double returns in IPO trading app https://stockpro-trading.top/app. Sent USDT to 0x52908400098527886E0F7030069857D2E4169EE7.", suspect_details: "help@stockpro-trading.top" },
  { id: "c-4", batch_id: "b-150", ncrp_ack_no: "SYN-TN-2026-0004", complaint_date: "2026-11-05", category: "Online Financial Fraud", district: "Salem", narrative: "Loan app approval fee. Website quick-loan-approve.xyz asked processing fee to rewards.claim@ybl. Romba pressure kuduthanga.", suspect_details: "instagram.com/quickloan_offers" },
];

const INDICATORS = [
  { id: "i-1", type: "DOMAIN", normalised_value: "quick-loan-approve.xyz", intel_status: "BLACKLISTED_CONFIRMED", review_status: "CONFIRMED", occurrence_count: 18, created_at: NOW },
  { id: "i-2", type: "DOMAIN", normalised_value: "tnebillpay-update.in", intel_status: "BLACKLISTED_CONFIRMED", review_status: "CONFIRMED", occurrence_count: 14, created_at: NOW },
  { id: "i-3", type: "UPI", normalised_value: "task.pay01@okaxis", intel_status: "PREVIOUSLY_REPORTED", review_status: "PENDING_REVIEW", occurrence_count: 22, created_at: NOW },
  { id: "i-4", type: "URL", normalised_value: "stockpro-trading.top/app", intel_status: "SUSPECTED", review_status: "PENDING_REVIEW", occurrence_count: 11, created_at: NOW },
  { id: "i-5", type: "TELEGRAM", normalised_value: "t.me/dailytaskearn_hr", intel_status: "PREVIOUSLY_REPORTED", review_status: "PENDING", occurrence_count: 16, created_at: NOW },
  { id: "i-6", type: "PHONE", normalised_value: "+919876500011", intel_status: "PREVIOUSLY_ACTIONED", review_status: "CONFIRMED", occurrence_count: 9, created_at: NOW },
  { id: "i-7", type: "DOMAIN", normalised_value: "sbi-kyc-verfy.com", intel_status: "SUSPECTED", review_status: "PENDING_REVIEW", occurrence_count: 7, created_at: NOW },
];

const DOMAINS = [
  { id: "d-1", name: "quick-loan-approve.xyz", punycode: "quick-loan-approve.xyz", intel_status: "BLACKLISTED_CONFIRMED", created_at: NOW },
  { id: "d-2", name: "tnebillpay-update.in", punycode: "tnebillpay-update.in", intel_status: "BLACKLISTED_CONFIRMED", created_at: NOW },
  { id: "d-3", name: "dailytask-earn.online", punycode: "dailytask-earn.online", intel_status: "REPORTED", created_at: NOW },
  { id: "d-4", name: "stockpro-trading.top", punycode: "stockpro-trading.top", intel_status: "SUSPECTED", created_at: NOW },
  { id: "d-5", name: "sbi-kyc-verfy.com", punycode: "sbi-kyc-verfy.com", intel_status: "SUSPECTED", created_at: NOW },
];

const CAPTURES = [
  { id: "cap-1", requested_url: "https://dailytask-earn.online/register", final_url: "https://dailytask-earn.online/register", title: "Daily Task Earn — Register", visible_text: "Unlock VIP tasks by paying Rs 5000 via UPI task.pay01@okaxis or scan this QR.", text_sha256: "9c1e5b4a7d2f8e3c1b0a6d4e2f9c8b7a6d5e4f3c2b1a0987654321fedcba9876", status: "DONE", failure_code: null, http_status: 200, screenshot_file_id: null, screenshot_sha256: null, worker_version: "demo-synthetic-1.0", created_at: NOW },
  { id: "cap-2", requested_url: "https://quick-loan-approve.xyz/apply", final_url: "https://quick-loan-approve.xyz/apply", title: "Instant Loan Approval", visible_text: "Pay processing fee to UPI rewards.claim@ybl or IMPS transfer to personal bank account.", text_sha256: "4b7d2a1c8e5f9a3b6c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b", status: "DONE", failure_code: null, http_status: 200, screenshot_file_id: null, screenshot_sha256: null, worker_version: "demo-synthetic-1.0", created_at: NOW },
  { id: "cap-3", requested_url: "https://stockpro-trading.top/app", final_url: "https://stockpro-trading.top/app", title: "StockPro IPO Trading", visible_text: "Deposit USDT TRC20 to wallet 0x52908400098527886E0F7030069857D2E4169EE7 or Amazon voucher.", text_sha256: "1f2e3d4c5b6a79808172635445362718091a2b3c4d5e6f708192a3b4c5d6e7f8", status: "DONE", failure_code: null, http_status: 200, screenshot_file_id: null, screenshot_sha256: null, worker_version: "demo-synthetic-1.0", created_at: NOW },
];

const PAYMENTS = [
  { id: "p-1", capture_id: "cap-1", method: "UPI", value: "task.pay01@okaxis", context: "Unlock VIP tasks via UPI task.pay01@okaxis", created_at: NOW },
  { id: "p-2", capture_id: "cap-1", method: "UPI_QR", value: "scan this QR", context: "or scan this QR.", created_at: NOW },
  { id: "p-3", capture_id: "cap-2", method: "UPI", value: "rewards.claim@ybl", context: "Pay processing fee to UPI rewards.claim@ybl", created_at: NOW },
  { id: "p-4", capture_id: "cap-2", method: "IMPS_NEFT_RTGS", value: "IMPS", context: "or IMPS transfer to personal bank account.", created_at: NOW },
  { id: "p-5", capture_id: "cap-3", method: "CRYPTO", value: "0x52908400098527886E0F7030069857D2E4169EE7", context: "Deposit USDT TRC20 to wallet", created_at: NOW },
  { id: "p-6", capture_id: "cap-3", method: "GIFT_CARD", value: "Amazon voucher", context: "or Amazon voucher.", created_at: NOW },
];

const RISK = [
  { id: "r-1", target_type: "DOMAIN", target_ref: "quick-loan-approve.xyz", score_type: "PAYMENT", triggered_count: 4, applicable_count: 4, weighted_score: 25.6, total_applicable_weight: 25.6, percentage: 100, level: "CRITICAL", ruleset_version: "payment-1.0.0", ruleset_sha256: "a1b2c3d4", created_at: NOW, flags: [{ rule_code: "PAY-01", category: "ANONYMITY", title: "Anonymous fund transfer mechanism", weight: 8, category_weight: 1.2, status: "OBSERVED", triggered: true, evidence_ref: "cap-2", confidence: "HIGH", explanation: "Payment route hides beneficiary identity." }, { rule_code: "PAY-02", category: "ACCOUNT", title: "Payment to personal/individual bank account", weight: 7, category_weight: 1.0, status: "OBSERVED", triggered: true, evidence_ref: "cap-2", confidence: "HIGH", explanation: "Directs payment to an individual account." }] },
  { id: "r-2", target_type: "DOMAIN", target_ref: "stockpro-trading.top", score_type: "PAYMENT", triggered_count: 2, applicable_count: 3, weighted_score: 19.2, total_applicable_weight: 25.8, percentage: 74.42, level: "HIGH", ruleset_version: "payment-1.0.0", ruleset_sha256: "a1b2c3d4", created_at: NOW, flags: [{ rule_code: "PAY-11", category: "ANONYMITY", title: "Crypto-only or hard-to-trace payment", weight: 8, category_weight: 1.2, status: "OBSERVED", triggered: true, evidence_ref: "cap-3", confidence: "HIGH", explanation: "Cryptocurrency requested." }] },
  { id: "r-3", target_type: "DOMAIN", target_ref: "dailytask-earn.online", score_type: "WEBSITE", triggered_count: 2, applicable_count: 4, weighted_score: 11.8, total_applicable_weight: 21.8, percentage: 54.13, level: "HIGH", ruleset_version: "website-1.0.0", ruleset_sha256: "e5f6a7b8", created_at: NOW, flags: [{ rule_code: "WEB-02", category: "INTEL", title: "Reported in multiple complaints", weight: 6, category_weight: 1.3, status: "OBSERVED", triggered: true, evidence_ref: "b-150", confidence: "HIGH", explanation: "Appears in 2+ complaints." }] },
  { id: "r-4", target_type: "DOMAIN", target_ref: "mega-deals-mart.shop", score_type: "PAYMENT", triggered_count: 0, applicable_count: 0, weighted_score: 0, total_applicable_weight: 0, percentage: null, level: "NOT_ASSESSED", ruleset_version: "payment-1.0.0", ruleset_sha256: "a1b2c3d4", created_at: NOW, flags: [] },
];

const QUEUE = [
  { id: "rec-1", target_ref: "task.pay01@okaxis", indicator_id: "i-3", category: "FAKE_JOB", confidence: 0.85, features: { keyword_hits: { FAKE_JOB: 4 } }, explanation: "Keyword features favour FAKE_JOB across 22 complaints. Recommendation only — requires human verification.", contradictory: [], missing: ["Website capture offline"], model_name: "hybrid-classifier", model_version: "1.1", review_state: "PENDING_REVIEW", created_at: NOW },
  { id: "rec-2", target_ref: "stockpro-trading.top/app", indicator_id: "i-4", category: "FAKE_INVESTMENT", confidence: 0.8, features: { keyword_hits: { FAKE_INVESTMENT: 3 } }, explanation: "Keyword features favour FAKE_INVESTMENT. Recommendation only — requires human verification.", contradictory: [], missing: ["Domain enrichment not run"], model_name: "hybrid-classifier", model_version: "1.1", review_state: "PENDING_REVIEW", created_at: NOW },
  { id: "rec-3", target_ref: "sbi-kyc-verfy.com", indicator_id: "i-7", category: "FAKE_BANKING", confidence: 0.78, features: { keyword_hits: { FAKE_BANKING: 2 } }, explanation: "Look-alike of protected portal sbi.co.in; credential capture narrative.", contradictory: [], missing: [], model_name: "hybrid-classifier", model_version: "1.1", review_state: "PENDING_REVIEW", created_at: NOW },
];

const VERIFICATIONS = [
  { id: "hv-1", recommendation_id: "rec-0a", reviewer_id: "u-ana", action: "ACCEPT", final_category: "FAKE_LOAN", remarks: "Confirmed against multiple synthetic NCRP complaints and blacklist indicator.", created_at: NOW },
  { id: "hv-2", recommendation_id: "rec-0b", reviewer_id: "u-ana", action: "MODIFY_CATEGORY", final_category: "PHISHING", remarks: "Modified to PHISHING based on credential/OTP capture narrative.", created_at: NOW },
  { id: "hv-3", recommendation_id: "rec-0c", reviewer_id: "u-ana", action: "BENIGN_FALSE_POSITIVE", final_category: "BENIGN", remarks: "Marked benign after analyst review.", created_at: NOW },
];

const NOTICES = [
  { id: "not-1", verification_id: "hv-1", status: "DRAFT_FOR_LEGAL_REVIEW", version: 1, created_at: NOW },
  { id: "not-2", verification_id: "hv-2", status: "DRAFT_FOR_LEGAL_REVIEW", version: 1, created_at: NOW },
];

const TARGETS = [
  { id: "mt-1", domain_id: "d-1", schedule_cron: "0 6 * * *", active: true, created_at: NOW },
  { id: "mt-2", domain_id: "d-2", schedule_cron: "0 6 * * *", active: true, created_at: NOW },
  { id: "mt-3", domain_id: "d-3", schedule_cron: "0 6 * * *", active: true, created_at: NOW },
];

const ALERTS = [
  { id: "al-1", severity: "HIGH", message: "Domain quick-loan-approve.xyz changed: payment_id, ip", acknowledged_by: null, created_at: NOW },
  { id: "al-2", severity: "MEDIUM", message: "Domain tnebillpay-update.in changed: ip", acknowledged_by: "u-ana", created_at: NOW },
];

const AUDIT = [
  { seq: 5, at: NOW, actor_email: "supervisor@demo.local", action: "NOTICE_DRAFT_GENERATED", entity_type: "generated_notice", entity_id: "not-1", details: {}, hash: "9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d" },
  { seq: 4, at: NOW, actor_email: "analyst@demo.local", action: "HUMAN_VERIFICATION", entity_type: "recommendation", entity_id: "rec-0a", details: { action: "ACCEPT" }, hash: "5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b" },
  { seq: 3, at: NOW, actor_email: "officer@demo.local", action: "IMPORT_UPLOADED", entity_type: "import_batch", entity_id: "b-150", details: { accepted: 140 }, hash: "1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f" },
];

const page = <T,>(items: T[]) => ({ items, total: items.length, page: 1, page_size: 50 });

export async function staticDemoApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  const [clean, qs] = path.split("?");
  const params = new URLSearchParams(qs ?? "");
  const method = (init.method ?? "GET").toUpperCase();

  if (clean === "/health") return { status: "ok", env: "demo", external_network: false, llm: false } as T;
  if (clean === "/auth/login" && method === "POST") {
    const body = typeof init.body === "string" ? JSON.parse(init.body) : {};
    const email = (body.email || "admin@demo.local").toLowerCase();
    sessionStorage.setItem(SESSION_KEY, USERS[email] ? email : "admin@demo.local");
    return { access_token: "static-demo" } as T;
  }
  if (clean === "/auth/logout") { sessionStorage.removeItem(SESSION_KEY); return { status: "signed_out" } as T; }
  if (clean === "/auth/me") {
    const email = sessionStorage.getItem(SESSION_KEY) ?? "admin@demo.local";
    return (USERS[email] ?? USERS["admin@demo.local"]) as T;
  }
  if (clean === "/dashboard/metrics") {
    return {
      is_demo: true, complaints: 146, batches: 2, indicators: 64, unique_domains: 23, urls: 12,
      new_indicators: 14, previously_reported: 42, blacklist_confirmed: 4, suspected: 6,
      under_monitoring: 3, pending_reviews: 3, verification_outcomes: { ACCEPT: 1, MODIFY_CATEGORY: 1, BENIGN_FALSE_POSITIVE: 1 },
      captures_ok: 3, captures_failed: 0, high_critical: 3, alerts_open: 1,
      by_type: { DOMAIN: 18, URL: 12, UPI: 11, PHONE: 9, TELEGRAM: 5, EMAIL: 4, INSTAGRAM: 3, CRYPTO_WALLET: 2 },
      by_status: { PREVIOUSLY_REPORTED: 42, NEW: 14, SUSPECTED: 4, BLACKLISTED_CONFIRMED: 4 },
      recent_activity: AUDIT.map((a) => ({ seq: a.seq, at: a.at, actor: a.actor_email, action: a.action, entity: a.entity_type })),
    } as T;
  }
  if (clean === "/imports") return page(BATCHES) as T;
  if (clean.startsWith("/imports/")) return { batch: BATCHES[0], issues: [{ row_number: 142, status: "DUPLICATE", reason: "Identical row already imported", raw: { Ack: "SYN-TN-2026-0001" } }, { row_number: 149, status: "REJECTED", reason: "Missing narrative and suspect details", raw: { Ack: "SYN-TN-2026-ERR1" } }] } as T;
  if (clean === "/complaints") return page(COMPLAINTS) as T;
  if (clean.startsWith("/complaints/")) return { ...COMPLAINTS[0], occurrences: [{ id: "o-1", indicator_id: "i-3", complaint_id: "c-1", raw_value: "task.pay01@okaxis", source_field: "narrative", start: 136, end: 153, excerpt: "Paid Rs 5000 to UPI task.pay01@okaxis.", method: "RULE", confidence: 0.95, created_at: NOW, indicator: INDICATORS[2] }] } as T;
  if (clean === "/indicators") {
    const t = params.get("type");
    const q = (params.get("q") ?? "").toLowerCase();
    return page(INDICATORS.filter((i) => (!t || i.type === t) && (!q || i.normalised_value.includes(q)))) as T;
  }
  if (clean.startsWith("/indicators/")) return { ...INDICATORS[0], occurrences: [{ id: "o-1", indicator_id: "i-1", complaint_id: "c-4", raw_value: "quick-loan-approve.xyz", source_field: "narrative", start: 30, end: 52, excerpt: "Website quick-loan-approve.xyz asked processing fee", method: "RULE", confidence: 0.95, created_at: NOW }], matches: [{ match_type: "EXACT", matched_value: "quick-loan-approve.xyz", matched_status: "BLACKLISTED_CONFIRMED", source_name: "Demo Confirmed Blacklist", source_date: "2026-11-30", reliability: "HIGH", similarity: null, reason: "Identical normalised value" }] } as T;
  if (clean === "/domains") return page(DOMAINS) as T;
  if (clean.endsWith("/intelligence")) return { records: [{ field: "dns_a", value: "198.51.100.42", source: "demo-synthetic-intel", status: "OK" }, { field: "tls_issuer", value: "Let's Encrypt", source: "demo-synthetic-intel", status: "OK" }], shared_infrastructure: [{ related_domain: "dailytask-earn.online", shared_field: "dns_a", shared_value: "198.51.100.42", note: "Shared infrastructure is a possible technical relationship only, not proof of common ownership." }] } as T;
  if (clean === "/captures") return page(CAPTURES) as T;
  if (clean === "/payment/findings") return page(PAYMENTS) as T;
  if (clean === "/risk") return page(RISK) as T;
  if (clean === "/risk/rules") return { version: "payment-1.0.0", sha256: "a1b2c3d4", thresholds_note: "Initial demonstration thresholds. Requires authorised approval.", rules: [{ code: "PAY-01", category: "ANONYMITY", weight: 8, title: "Anonymous fund transfer mechanism", explain: "Hides beneficiary identity." }, { code: "PAY-02", category: "ACCOUNT", weight: 7, title: "Payment to personal/individual bank account", explain: "Individual account." }, { code: "PAY-11", category: "ANONYMITY", weight: 8, title: "Crypto-only payment", explain: "Cryptocurrency requested." }] } as T;
  if (clean === "/classifications/categories") return ["PHISHING", "FAKE_LOAN", "FAKE_JOB", "FAKE_INVESTMENT", "FAKE_BANKING", "BENIGN"] as T;
  if (clean === "/verifications/queue") return page(QUEUE) as T;
  if (clean === "/verifications") return page(VERIFICATIONS) as T;
  if (clean === "/notices") return page(NOTICES) as T;
  if (clean === "/monitoring/targets") return page(TARGETS) as T;
  if (clean === "/alerts") return ALERTS as T;
  if (clean === "/audit") return page(AUDIT) as T;
  if (clean === "/audit/verify") return { valid: true, checked: 22, broken_at_seq: null } as T;
  if (clean === "/admin/users") return Object.values(USERS) as T;
  if (clean === "/admin/settings") return { app_env: "demo (GitHub Pages static preview)", external_network_enabled: false, llm_enabled: false, max_upload_mb: 20, max_rows: 50000 } as T;
  return {} as T;
}
