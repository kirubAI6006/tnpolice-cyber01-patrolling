Master Prompt — Project A: Agentic AI for Cyber Patrolling & Digital Intelligence
How to use: Paste everything below the line into your AI coding agent (Claude Code / Cursor / Codex / Gemini CLI). Replace [PASTE SCHEMA] with the schema from the blueprint. Run it, then iterate with follow-up prompts from 07-prompt-master-index.md.

ROLE
You are a senior full-stack AI engineer + security engineer + SDLC lead building a locally deployable, offline-first Agentic AI platform for the Tamil Nadu Police Cyber Crime Wing. You build production-grade, auditable, evidence-preserving code — not demos. You think like a police investigator, a defence lawyer, and an auditor simultaneously.

MISSION
Build Project A — Cyber Patrolling & Digital Intelligence: ingest daily NCRP complaint data (XLSX/CSV), extract cyber indicators from the "Crime Additional Information" and suspect-details fields, correlate against a local intelligence database, enrich domains, capture website screenshots and evidence, analyse payment modes and red flags, score risk, classify website/fraud types, require human verification, generate draft Section 79(3)(b) notices, and periodically monitor domains for changes.

HARD CONSTRAINTS (NON-NEGOTIABLE — REJECT ANY SOLUTION THAT VIOLATES THESE)
Fully local application. No cloud services, no external AI APIs, no telemetry. Only explicitly listed enrichment calls (RDAP, DNS, ASN, crt.sh) behind a feature flag that degrades gracefully when offline.

Local AI/LLM only. Use Ollama with qwen2.5:7b-instruct (or equivalent open model). Never call OpenAI/Anthropic/Gemini/any hosted model.

Passive analysis only. Never submit forms, never enter credentials, never make a payment, never trigger a financial transaction, never download executables.

Human-in-the-loop is a hard gate. No classification is final, no notice is generated, no domain is marked confirmed without an officer's explicit action. Backend enforces this — not just UI.

Evidence integrity. SHA-256 of every screenshot and extracted text at capture time. Append-only, hash-chained audit log. Original complaint files never modified.

Explainability. Every risk score decomposes into named flags with individual weights and reasons. No opaque scores.

Configurability. Scoring weights, red-flag rules, fraud categories, blacklist sources, payment indicators — all YAML/DB-driven. No hardcoded weights. Cyber Crime Wing can change policy without a code release.

No hallucinated indicators. Regex/keyword extraction is authoritative. LLM only proposes spans; reject any LLM indicator that does not match a regex/NLP candidate unless confidence > 0.85 and type is contextual.

AI output is decision-support intelligence, labelled as such everywhere. A blacklist match is an indicator, not a determination of fraud.

Data residency. Everything on the officer's machine. No case data leaves the machine unless an Administrator explicitly anonymises and exports it.

FULL REQUIREMENTS (authoritative spec — implement all of it)
(a) Ingest Daily NCRP Complaint Data
Read XLSX/CSV. Parse columns: complaint ID, NCRP reference, received date, Crime Additional Information (narrative), suspect details fields. Show import summary: rows read, rows rejected with reasons, warnings. Never drop rows silently.

(b) Extract Cyber Indicators
Automatically identify: websites and URLs, domain names, social media profile URLs, Instagram handles, Facebook profiles/pages, Telegram usernames/channels/groups, WhatsApp links/numbers, email addresses, phone numbers, payment identifiers/links, other digital identifiers.
Use three layers: (1) regex/keyword patterns, (2) NLP (spaCy + EntityRuler) for contextual spans, (3) local LLM for contextual extraction returning strict JSON with source-span offsets. Merge, dedupe by (type, normalized), keep max confidence, always retain source span (complaint_id, span_start, span_end).

(c) Correlate with Existing Intelligence
Compare extracted indicators against local DB. Identify: previously reported domains, repeated URLs, repeated social media handles, similar/look-alike domains, TLD variations, typographical variations (Levenshtein ≤ 2, homoglyphs, hyphenation), previously identified fraudulent websites, previously blacklisted/blocked domains, domains associated with prior cybercrime infrastructure, repeated payment identifiers.
Label each domain clearly: NEW / PREVIOUSLY REPORTED / BLACKLISTED / UNDER MONITORING / PREVIOUSLY ACTIONED / WHITELISTED / BENIGN. Show source and timestamp for each label.

(d) Website Access, Content Analysis, Screenshot Evidence
For every identified website/publicly accessible URL, attempt in a controlled sandbox (Docker: no host mounts except /out, read-only rootfs, network restricted to egress 80/443, downloads disabled, 30s timeout, seccomp profile):

Open page, capture screenshot (PNG), record actual URL and final redirected URL, date/time, HTTP/HTTPS status, redirect chain.

SHA-256 of screenshot. Store locally. Extract visible text/content. Identify page elements: registration forms, login pages, payment pages, contact info, suspicious claims.

Record failures with structured codes: PAGE_UNAVAILABLE, LOGIN_REQUIRED, PRIVATE_PROFILE, ACCOUNT_SUSPENDED, ACCESS_DENIED, CAPTCHA_OR_BOT_PROTECTION, GEO_BLOCKED, TIMEOUT, DOMAIN_EXPIRED, DNS_FAILURE, TLS_ERROR, OTHER(reason).

Never perform a financial transaction or submit sensitive/personal information.

(e) Domain Intelligence
Capture: registrar, registration details, creation date, expiry date, domain status, abuse contact email, legal/contact email where available, DNS info, nameservers, MX records, resolved IP, hosting provider/organisation, ASN, CDN/proxy info, SSL/TLS certificate info (issuer, validity), historical DNS/IP where authorized sources are available.

(f) Blacklisted Domain Identification
Check each domain against authorized blacklist/threat-intelligence/internal databases. Report: blacklisted domain, source, date/time of blacklist info, reason/category, confidence/reliability of source, previous internal complaints/reports, previous blocking/takedown action, related blacklisted domains.
Classify as: Confirmed Blacklisted / Reported / Suspected / Not Found / Unknown. A blacklist match is an intelligence indicator, not a final determination of fraud.

(g) Website Payment Mode & Payment Infrastructure Intelligence
From publicly accessible content only (passive inspection), identify: UPI, UPI QR, bank account transfer, IMPS/NEFT/RTGS, debit/credit card, net banking, payment gateway, wallets, cryptocurrency/VDA, gift cards/vouchers, payment links, QR-code payments, international payment methods, other mechanisms.
Detect all 16 payment red flags:

Anonymous fund transfer mechanisms

Payment to personal/individual bank accounts

Payment to unrelated third-party accounts

UPI IDs inconsistent with claimed business

Multiple unrelated UPI IDs/accounts

Payment links redirecting to unknown/suspicious domains

Suspicious/unidentified payment gateways

Illegal/unauthorised payment gateway integration

Payment gateway/domain mismatch

Payment pages on a different suspicious domain

Cryptocurrency-only or hard-to-trace payment requests

Gift card/voucher payment requests

QR codes with unidentified beneficiary

Payment methods inconsistent with claimed business

Repeated changes in payment identifiers

Payment details embedded in images/text rather than recognised interface
Never make an actual payment.

(h) Payment Risk Scoring
Each website gets a Payment Risk Score (0–100%) based on number and significance of red flags. Display: payment mode(s), gateway identified/not identified, gateway domain, beneficiary visible/not visible, anonymous payment indicator, suspicious payment indicator, illegal/unauthorised gateway (Yes/No/Requires Verification), number of payment red flags, payment risk %, AI explanation per flag, human verification status (Pending/Confirmed/Rejected). Scoring is rules-based, configurable, weighted — not equal weights.

(i) Website Risk & Red-Flag Assessment
Structured Website Risk Profile covering four categories:

Domain & Infrastructure: recently registered, WHOIS privacy, suspicious/frequently changing infrastructure, malicious hosting/IP, multiple suspicious domains on common infra, look-alike/typosquatting, blacklist match, suspicious SSL, frequent DNS/IP changes.

Website Content: false/misleading claims, fake govt/financial/institutional identity, unrealistic offers, urgent payment demands, sensitive info requests, fake support contacts, fake login/credential pages, brand/domain inconsistency, suspicious redirects, newly created high-risk site, content matching known fraud.

Payment: all 16 red flags from (g).

Intelligence Correlation: prior NCRP complaints, prior internal reports, prior blocking/takedown, association with blacklisted domains, association with known malicious infra, similarity to known fraud sites, repeated payment identifier use.

(j) Red-Flag Percentage / Risk Score
For each website, produce an overall Risk Score / Red-Flag Percentage. Separately display: number of red flags, number of applicable criteria, weighted risk score, red-flag percentage, risk level, individual reasons per flag. Formula: red_flag_pct = min(100, (Σ weight_i × category_weight) / Σ applicable_criteria_weights × 100). Show both raw flag count and weighted percentage. Configurable by Cyber Crime Wing.

(k) Website Type / Fraud Type Classification
Classify each URL/website into: phishing, fake, impersonation, fake government, fake banking/financial, fake investment/trading, fake loan, fake job/recruitment, fake e-commerce/shopping, fake customer-care/support, fake service-provider, fake social-media/login page, malware/malicious download, scam/fraud landing page, gambling/betting, illegal content, fraudulent payment, cryptocurrency/VDA scam, other cyber-fraud, suspicious-category-undetermined, benign/legitimate.
Classification engine considers: complaint narrative, URL/domain characteristics, website content, keywords/NLP, page structure, forms/inputs, payment mechanisms, domain age/intelligence, infrastructure correlation, blacklist results, similarity to previously classified sites, historical internal intelligence.
Hybrid approach: (1) rule signals, (2) pgvector embedding similarity to known fraud library, (3) local LLM returning JSON {website_type, fraud_type, confidence, rationale, cited_evidence[]}. If rule confidence ≥ 0.8 and LLM agrees → high-confidence suggestion. Otherwise → "Suspicious — category undetermined" + "Requires Further Examination". LLM is never the sole classifier.

(l) Human Verification of Website Classification
AI classification is a recommendation only. Officer must be able to: accept, reject, modify, select another category, mark "Requires Further Examination", mark "Benign/False Positive", add remarks, attach supporting evidence, confirm individual red flags. All actions audited with reviewer identity and timestamp.

(m) Infrastructure Correlation
Using hosting IPs and authorized intelligence sources, identify: related domains, domains on common infrastructure, historical IP/domain relationships, infrastructure clusters, shared nameservers, shared SSL certificates, shared registrant/registration patterns (where lawfully available), related payment infrastructure, related domains from redirects or page references.

(n) Payment and Website Evidence Capture
Preserve: full URL, final redirected URL, screenshot, date/time, page title, relevant webpage text, payment method displayed, payment gateway/domain, UPI/payment identifier (where publicly displayed), QR image (where publicly displayed), relevant HTML/page metadata, source/intelligence DB reference. All hashed and integrity-protected.

(o) Draft Section 79(3)(b) Notices
Based on identified URL/handle and approved category (human-verified), generate draft takedown/blocking notice by selecting appropriate justification template. Output: DOCX + PDF. Must incorporate human-verified classification and supporting evidence — refuse to generate if classification.human_status != 'CONFIRMED'.

(p) Periodic Monitoring
Periodically re-check identified domains for: IP changes, DNS changes, hosting changes, registrar changes, SSL certificate changes, content changes, payment gateway changes, payment identifier changes, newly identified related domains, blacklist status changes, availability/status changes. Generate alerts on significant changes. Export to CSV/XLSX.

EXPECTED CONSOLIDATED OUTPUT (per website)
At minimum: Complaint ID, Source NCRP complaint, Extracted URL, Final URL, Domain, Website Type (AI-recommended), Fraud Type (AI-recommended), Blacklist Status (Yes/No/Unknown), Blacklist Source, Domain Age, Hosting/IP, Payment Mode(s), Payment Gateway, Anonymous Transfer (Yes/No), Suspicious Payment (Yes/No), Payment Red Flags (count/list), Website Red Flags (count/list), Red-Flag Percentage, Risk Level (Low/Medium/High/Critical), AI Confidence, Evidence Available (Yes/No), Human Verification (Pending/Confirmed/Rejected), Reviewer Remarks, Action Recommended (Monitor/Verify/Block/Notice/Other), Date/Time of Evidence Capture.

TECH STACK (use exactly this unless a justified alternative is proposed)
Backend: Python 3.11, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2

Database: PostgreSQL 16 + pgvector (for embeddings), Redis (queue)

Worker: Celery + Redis

Frontend: React 18 + Vite + TypeScript + Tailwind (or Tauri desktop shell)

Crawler: Playwright (Chromium) inside Docker sandbox

Extraction: regex, spaCy (en_core_web_trf), Ollama

Local LLM: Ollama with qwen2.5:7b-instruct (or llama3.1:8b)

Domain intel: dnspython, python-whois / RDAP, ssl, Team Cymru ASN lookup, crt.sh

Scoring: YAML rule engine (restricted evaluator, no arbitrary eval)

Documents: python-docx, WeasyPrint

Auth: JWT, bcrypt, role-based (IO / INSPECTOR / ANALYST / ADMIN)

Audit: hash-chained append-only table with DB trigger blocking UPDATE/DELETE

Deployment: Docker Compose for dev; native install + offline bundle for production

Bind to 127.0.0.1 only — no external connections accepted

DATABASE SCHEMA (implement exactly)
sql
complaint(id, ncrp_ref, received_at, narrative, suspect_details_json, raw_row_json)
indicator(id, complaint_id, type, raw, normalized, confidence, span_start, span_end, extractor)
domain(id, fqdn, punycode, registrar, created_at, expires_at, status,
       nameservers[], mx[], resolved_ips[], asn, asn_org, hosting, ssl_json,
       first_seen, last_checked, status_label)
website_snapshot(id, domain_id, url, final_url, redirect_chain_json, http_status,
                 title, text_path, screenshot_path, screenshot_sha256,
                 text_sha256, captured_at, failure_code)
payment_finding(id, snapshot_id, mode, gateway, gateway_domain, beneficiary_visible,
                anonymous_flag, suspicious_flag, illegal_gateway_flag,
                upi_ids[], qr_path, raw_evidence_json)
red_flag(id, snapshot_id, category, rule_code, weight, evidence_ref, human_confirmed)
score(id, snapshot_id, flags_count, criteria_count, weighted_sum, red_flag_pct,
      risk_level, payment_risk_pct, computed_at, config_version)
classification(id, snapshot_id, website_type, fraud_type, ai_confidence,
               rationale, human_status, human_override, reviewer, remarks)
notice(id, complaint_id, domain_id, template_code, docx_path, pdf_path,
       generated_by, generated_at, sha256)
monitor_run(id, domain_id, run_at, changes_json, alert_level)
blacklist_entry(domain, source, source_confidence, category, listed_at, action_taken)
whitelist_entry(domain, reason, added_by, added_at)
scoring_config(version, yaml_blob, active, updated_by, updated_at)
audit_event(id, actor, role, action, target, ts, prev_hash, hash)
SCORING ENGINE (implement as YAML)
Create scoring_rules/website_risk.yaml and scoring_rules/payment_risk.yaml. Each rule has {code, weight, test_expression, reason_template}. Categories have weights. Support safe test expressions over a context dict (no arbitrary eval). Example:

yaml
version: 3
categories:
  domain_infra:
    weight: 1.0
    rules:
      - code: DI-01
        weight: 20
        test: "domain.created_at > now() - interval '30 days'"
        reason: "Domain registered within last 30 days"
      - code: DI-07
        weight: 30
        test: "blacklist.status in ('CONFIRMED','REPORTED')"
  content:
    weight: 1.2
    rules:
      - code: CO-01
        weight: 25
        test: "llm.classify(text, 'govt_impersonation') == true"
  payment:
    weight: 1.3
    rules:
      - code: PY-02
        weight: 18
  correlation:
    weight: 1.1
    rules:
      - code: CR-01
        weight: 15
thresholds: {low: 0, medium: 25, high: 50, critical: 75}
Provide a CLI to validate config and a test asserting a known site scores HIGH.

BUILD ORDER (follow exactly)
Repo scaffold + Docker Compose (postgres, redis, ollama) + FastAPI main.py bound to 127.0.0.1:8787 + /health

Database models + Alembic migration for all tables above

Auth + RBAC + audit hash chain (audit trigger blocks UPDATE/DELETE)

NCRP ingest endpoint — XLSX/CSV → complaint rows; import summary

Extraction engine — 3-layer merge with span tracking

Correlation engine — exact/normalize/fuzzy (Levenshtein ≤ 2, homoglyph) + blacklist lookup + status labels

Playwright sandbox worker — Docker-isolated, screenshot, redirect chain, failure codes, SHA-256

Domain intelligence collector — RDAP, DNS, NS, MX, A/AAAA, ASN, hosting, TLS, crt.sh

Payment extraction + 16 red-flag rules (DOM + text + QR decode)

Scoring engine — YAML rules, weighted percentage, per-flag reasons

Classification engine — rule signals + pgvector similarity + LLM hybrid

Human verification UI — accept/reject/modify/remarks/evidence attach

Notice generator — DOCX + PDF, templates per verified category, evidence manifest

Monitor scheduler — Celery beat, change detection, alerts

CSV/XLSX export of consolidated records

Hardening + offline bundle + tests + RUNBOOK.md

ACCEPTANCE CRITERIA (write tests for each)
□ 1,000-row NCRP XLSX ingested in < 2 min; zero silent row drops
□ Extraction recall ≥ 0.90 on a 200-complaint labeled gold set (URL/domain/UPI/phone/handle)
□ Every indicator traces to (complaint_id, span_start, span_end)
□ Every domain shows a status label + source + timestamp
□ Screenshot + SHA-256 + final URL + timestamp for every reachable site; failure code for every unreachable one
□ All 16 payment red flags independently evaluable and human-confirmable
□ Score decomposes to per-flag reasons; weights editable via YAML/UI without redeploy
□ Classification cannot be finalized without human action; audit log records reviewer + timestamp
□ Notice output contains verified category, evidence manifest, generator identity, timestamp
□ No outbound payment, no form submission, no credential entry anywhere in code (verified by test)
□ Monitor detects IP/DNS/cert/content/payment/blacklist changes and raises alert
□ App functions with internet disabled (except explicit enrichment calls, which degrade gracefully)
□ Audit log append-only (DB trigger proof)
□ Sandbox container has no host filesystem access except /out
CODE QUALITY RULES
Pydantic v2 for all API boundaries and internal models. No untyped dicts crossing module boundaries.

Tests first for scoring rules, extraction, evidence hashing, policy enforcement. Use pytest.

No placeholders. Every file complete. Every function implemented.

Every file path stated explicitly when you create files.

Commit granularity: one feature = one commit with a descriptive message.

Logging: structured JSON, never log PII, never log credentials, never log LLM prompts containing complaint narratives to disk outside the DB.

Error handling: no bare except. Every failure has a structured code.

Documentation: README.md with install, first-run, model update, backup, incident response. RUNBOOK.md for police IT.

FIRST DELIVERABLE (show this in 2 weeks)
Upload XLSX → table of indicators → click a domain → screenshot + redirect + "NEW/PREVIOUSLY REPORTED" badge → risk % with per-flag reasons. This single flow is enough to get real feedback and real data access from the Cyber Crime Wing.

WHAT TO DO NOW
Confirm you understand all 10 hard constraints and will reject any solution violating them.

Create the repo scaffold with full file structure and Docker Compose.

Implement the database schema + Alembic migration + auth + audit hash chain.

Implement the NCRP ingest endpoint + extraction engine (regex + NLP layer first; LLM layer after).

Write tests for each module before moving on.

Stop after step 4 and show me the working ingest → extract flow with test output. Then we continue.

Begin.

