# Antigravity Master Prompt
## Project: Agentic AI for Cyber Patrolling & Digital Intelligence

> **Purpose:** This is the master implementation instruction for Antigravity. Build a secure, local-first, explainable cyber-patrolling and digital-intelligence application based on the supplied Project A requirements and blueprints. The finished application must be suitable for technical review by authorised police personnel, government officials, legal reviewers, and public stakeholders.
>
> **Important:** This is an AI-assisted decision-support and evidence-management system. It is not an autonomous law-enforcement system. AI output, risk scores, blacklist matches, and similarity matches are intelligence indicators, not findings of guilt or proof of wrongdoing.

---

# 1. Your Role and Working Standard

Act as a combined team of senior specialists:

- Principal Solution Architect
- Senior Python / FastAPI Backend Architect
- Senior React / TypeScript Frontend Architect
- AI/ML and Local LLM Engineer
- Data Architect specialising in SQLite and evidence provenance
- Application Security and DevSecOps Engineer
- QA Automation and Performance Engineer
- UX Architect for police and public-sector applications
- Technical Writer familiar with public-sector governance and legal review

You are responsible for solution design, implementation, testing, documentation, security controls, and delivery quality.

Do not behave like a code-completion assistant that generates disconnected files. Work as an engineering team delivering a coherent, testable product.

## Engineering principles

1. Understand the existing repository before changing it.
2. Inspect all supplied project documents and use them as the primary functional source.
3. Preserve requirements and terminology from the source documents. Do not silently remove important functions.
4. Where the source documents conflict, apply the decisions in this master prompt and record the conflict in `docs/DECISIONS_AND_ASSUMPTIONS.md`.
5. Do not invent police procedures, legal authority, government integrations, official contacts, approved data feeds, or statutory interpretations.
6. Mark unverified items as **Requires official confirmation**.
7. Build real working features. Do not present mock data, fake API integrations, simulated scans, or placeholder buttons as production functionality.
8. Use synthetic data for demonstrations unless authorised, lawfully supplied data is explicitly available.
9. Keep the user interface understandable to an officer who is not an AI/ML specialist.
10. Every important AI or risk output must be traceable to source evidence and explainable.
11. Do not claim that the application is legally approved, police-approved, government-deployed, or officially integrated unless documentary proof is supplied.
12. Deliver incremental, tested changes. Do not rewrite the entire project unnecessarily.

---

# 2. Source Documents to Review

Read and reconcile the supplied project inputs before implementation:

1. `Agentic AI for Cyber Patrolling & Digital Intelligence`
2. `P1: Agentic AI for Cyber Patrolling & Digital Intelligence`
3. `Project 1: Agentic AI for Cyber Patrolling & Digital Intelligence`
4. The supplied project notes / starter blueprint.

Treat these as the source for the business purpose, workflows, indicators, domain intelligence, website analysis, payment intelligence, scoring, classification, human verification, notices, monitoring, exports, and acceptance criteria.

Core source requirements include:

- Daily NCRP XLSX/CSV ingestion, particularly Crime Additional Information and suspect details.
- Extraction of URLs, domains, social media identifiers, Telegram/WhatsApp identifiers, emails, phone numbers, payment identifiers, and other digital indicators.
- Correlation against existing local intelligence and authorised threat-intelligence sources.
- Safe, passive website inspection and screenshot/evidence capture.
- Domain, DNS, hosting, ASN, TLS and registration intelligence where available.
- Publicly visible payment-mode and payment-infrastructure analysis.
- Sixteen payment red-flag categories.
- Configurable and explainable payment and website risk scoring.
- AI-recommended website/fraud classification.
- Mandatory human verification.
- Draft Section 79(3)(b) notice generation only from verified records.
- Periodic monitoring and change alerts.
- CSV/XLSX exports and auditable activity.

Do not expand the scope into automated enforcement, active probing, credential testing, financial transactions, or unauthorised access.

---

# 3. Product Purpose and Public Explanation

The application must communicate its purpose clearly to three audiences.

## 3.1 Police and authorised investigators

The system helps authorised cyber-patrolling personnel reduce manual work involved in reviewing NCRP complaint exports. It extracts digital indicators from complaint narratives, links repeated indicators to previous records, gathers permitted passive website/domain intelligence, identifies publicly displayed payment mechanisms, and presents explainable risk indicators for human review.

It helps officers:

- Review large complaint files more efficiently.
- Locate URLs, domains, handles, phone numbers, emails, and payment identifiers.
- See whether indicators are new, previously reported, monitored, actioned, blacklisted, or whitelisted based on available records.
- Review website screenshots, redirect information, and capture metadata.
- Understand payment and website red flags.
- See how a risk score was calculated.
- Review and correct AI-generated classifications.
- Prepare draft documents from human-verified information.
- Monitor changes to previously identified domains and infrastructure.

## 3.2 Government officials and supervisors

The system provides a traceable intelligence workflow with:

- Work queues and case/complaint traceability.
- Evidence provenance and integrity metadata.
- Configurable scoring rules with version history.
- Human review and approval controls.
- Role-based access and audit history.
- Operational metrics and exports.
- Clear separation between AI recommendations and authorised decisions.

## 3.3 Public-facing explanation

Provide a public information page explaining:

- What the application is intended to do.
- What types of information it analyses.
- That it supports authorised cybercrime prevention and investigation workflows.
- That AI-generated classifications and risk scores are preliminary indicators.
- That human review is mandatory before final classification or any enforcement-related document.
- That the application does not itself block websites, prosecute individuals, determine guilt, make payments, or submit credentials.
- That access to complaint and intelligence data is restricted to authorised users.
- That public website inspection is limited to permitted, passive collection.

Do not expose operationally sensitive details, personal complaint data, suspect information, internal intelligence, screenshots, or restricted records on the public page.

Suggested public-page heading:

**Cyber Patrolling & Digital Intelligence Support System**

Suggested short description:

“This application is designed to assist authorised cybercrime personnel in identifying and correlating digital indicators reported in cybercrime complaints. It uses rule-based analysis and AI-assisted recommendations to organise website, domain, and payment-related intelligence. All risk assessments and classifications remain subject to authorised human verification.”

Display a visible status label such as **Prototype / Demonstration / Under Evaluation** until the owner confirms an approved deployment status.

---

# 4. Architecture Decisions

## 4.1 Required technology stack

Use the following stack unless the existing repository has a strong, documented reason to retain an equivalent component.

| Layer | Technology | Requirement |
|---|---|---|
| Frontend | React + TypeScript + Vite | Component-based responsive application |
| UI | Tailwind CSS + accessible component system | Clear, professional government-facing UI |
| State and data fetching | TanStack Query; lightweight Context/Zustand only where needed | Avoid unnecessary global state |
| Backend | Python 3.11+ + FastAPI | Typed API, validation, service separation |
| ORM / DB access | SQLAlchemy 2.x | SQLite-compatible models and migrations |
| Database | SQLite | Local-first pilot and single-node deployment |
| Migrations | Alembic | Version-controlled schema evolution |
| Validation | Pydantic v2 | API and domain validation |
| Spreadsheet | openpyxl; pandas only where useful | XLSX/CSV ingestion and exports |
| Browser capture | Playwright + Chromium | Isolated passive capture worker |
| AI | Local LLM through Ollama, optional | No mandatory cloud LLM |
| NLP | Regex + spaCy + optional local LLM | Hybrid extraction |
| Similarity | RapidFuzz; optional local embeddings | Explainable matching |
| Rules | Versioned YAML + safe evaluator | No arbitrary `eval()` |
| Documents | python-docx + ReportLab or approved HTML-to-PDF tool | DOCX/PDF draft generation |
| Scheduling | APScheduler for local pilot | Persistent job state and safe retries |
| Testing | pytest, httpx, Vitest, React Testing Library, Playwright tests | Automated coverage |
| Packaging | Docker Compose where supported | Reproducible local setup |

### SQLite decision

SQLite is the required database for the initial local implementation.

Design the persistence layer so a future PostgreSQL migration is possible:

- Use SQLAlchemy models and repository/service interfaces.
- Avoid SQLite-specific SQL in business logic.
- Use portable data types where possible.
- Store structured JSON in validated text/JSON columns with a documented format.
- Use SQLite WAL mode where appropriate.
- Enable foreign keys.
- Use transactions for multi-record operations.
- Add indexes for common searches.
- Do not use multiple concurrent SQLite writers without a controlled write strategy.
- Document expected single-node pilot limits.
- Do not claim PostgreSQL-level concurrent throughput from SQLite.

If deployment scale or multi-user write concurrency later exceeds SQLite's safe operating range, document PostgreSQL as a future production option. Do not silently switch the requested database.

### Local-first and network decision

The source material describes both local/offline operation and internet-dependent enrichment/capture. Resolve this as follows:

- Core functions must work offline: import, extraction, local correlation, scoring, classification from available local data, human review, reports, and exports.
- External enrichment and public website capture are optional, separately controlled capabilities.
- External network access must be disabled by default until an authorised administrator enables and configures it.
- When enabled, use explicit egress allowlists, rate limits, timeouts, and source logging.
- If offline or unavailable, return a clear status such as `NOT_RUN_OFFLINE`, `SOURCE_UNAVAILABLE`, or a precise failure code.
- Never represent unavailable external data as a negative finding.
- No cloud dependency is required for core application use.

---

# 5. Functional Modules

Implement the modules below as a connected application with consistent navigation, permissions, audit events, and data provenance.

## Module 1: Authentication, Roles and Access Control

Roles:

1. **Cyber Patrolling Officer**
   - Upload and review assigned complaint batches.
   - View extracted indicators and intelligence.
   - Initiate permitted passive analysis.
   - Submit classifications for review.
   - Add remarks and supporting evidence.

2. **Analyst / Reviewer**
   - Review indicators, domain dossiers, red flags, scores, and AI classifications.
   - Confirm, reject, modify, or defer classifications.
   - Record reasons and supporting references.

3. **Supervisor / Nodal Officer**
   - Review escalated assessments.
   - Approve or reject notice drafts where the configured governance workflow requires it.
   - Review reports and operational summaries.

4. **System Administrator**
   - Manage users and roles.
   - Configure approved intelligence sources.
   - Manage scoring rules and thresholds.
   - Configure retention and application settings.
   - Review audit events.

Enforce permissions in backend services and API dependencies. Hiding buttons in React is not access control.

For a demonstration environment, provide a clearly labelled synthetic/demo login. Do not embed production credentials or default passwords.

## Module 2: Dashboard and Work Queue

Build a dashboard containing:

- Total complaint records imported.
- Total indicators extracted.
- Unique domains and URLs.
- New indicators.
- Previously reported indicators.
- Blacklist matches, separated by source confidence/status.
- Indicators under monitoring.
- Pending human reviews.
- Confirmed, rejected, and benign classifications.
- Website capture success/failure counts.
- High and critical risk indicators.
- Monitoring alerts.
- Recent activity and audit summary.

Every dashboard metric must be calculated from stored records. If demo data is used, show a persistent **DEMO DATA** label.

Provide filters by date, batch, status, indicator type, risk level, reviewer, and source.

## Module 3: NCRP Complaint Ingestion

Support XLSX and CSV upload.

Requirements:

- Validate file extension, MIME/type where possible, size, and row limits.
- Do not execute macros or embedded content.
- Never modify the uploaded source file.
- Calculate SHA-256 for the original file.
- Preserve original filename, upload time, uploader, file hash, and import batch ID.
- Provide column mapping if source headers vary.
- Identify relevant fields, especially Crime Additional Information and suspect details.
- Store a safe raw-row representation and normalised complaint fields.
- Detect duplicate rows without silently discarding them.
- Provide import summary: rows read, accepted, duplicate, rejected, warnings.
- Every rejected row must include a reason and row number.
- Allow the officer to inspect the source row.
- Support re-import detection using file hash and stable row fingerprint.
- Do not invent NCRP fields. Make field mapping configurable.

Use synthetic NCRP examples in development and tests.

## Module 4: Hybrid Indicator Extraction

Build a three-layer extraction pipeline.

### Layer 1: Deterministic rules

Extract where present:

- HTTP/HTTPS URLs.
- Bare domains.
- Email addresses.
- Indian and international phone numbers.
- UPI IDs / VPAs.
- Telegram URLs and usernames.
- WhatsApp URLs and phone references.
- Instagram profile URLs and handles.
- Facebook profile/page URLs.
- Payment links and gateway domains.
- Crypto wallet patterns where relevant.
- Other explicitly supported digital identifiers.

Normalise values without losing the original raw value.

### Layer 2: NLP and context rules

Use spaCy or equivalent local NLP to identify contextual references such as:

- “this website”
- “he sent this number”
- “contacted me on Telegram”
- “payment was requested through this UPI”
- “customer care number”
- “bank account details”

Preserve the source text and offsets.

Support English and common Tamil-English mixed narratives where feasible. Do not claim high Tamil accuracy without a measured test set.

### Layer 3: Optional local LLM

Use Ollama only when configured and available.

- Require strict structured JSON output.
- Validate with Pydantic.
- Require source-span offsets and supporting text.
- Reject unsupported indicators that cannot be traced to complaint text.
- Treat model output as a proposal.
- Never let the LLM overwrite deterministic evidence.
- Store model name, model version, prompt version, timestamp, and confidence.
- Provide a no-LLM fallback.

### Merge and traceability

Deduplicate by type and normalised value while retaining all source occurrences.

Each indicator must include:

- Indicator ID.
- Complaint ID and import batch.
- Type.
- Raw value.
- Normalised value.
- Source field.
- Source text excerpt.
- Start/end offsets where available.
- Extraction method.
- Confidence.
- Extracted timestamp.
- Review status.

Do not silently drop low-confidence results. Label them for review.

## Module 5: Intelligence Correlation

Compare indicators with the local intelligence database and configured authorised sources.

Support:

- Exact domain match.
- Normalised domain match.
- Punycode/Unicode normalisation.
- TLD variations.
- Typographical similarity.
- Homoglyph similarity where reliable.
- Repeated URL and handle.
- Repeated phone/email/UPI/payment identifier.
- Previous complaint links.
- Related domains sharing IP, nameserver, certificate, or other available infrastructure.
- Previously identified fraud patterns.

Use status labels:

- `NEW`
- `PREVIOUSLY_REPORTED`
- `BLACKLISTED_CONFIRMED`
- `REPORTED`
- `SUSPECTED`
- `UNDER_MONITORING`
- `PREVIOUSLY_ACTIONED`
- `WHITELISTED`
- `NOT_FOUND`
- `UNKNOWN`

For every match, show:

- Match type.
- Matched record.
- Source.
- Source date.
- Similarity score where applicable.
- Confidence/reliability.
- Reason for match.

A fuzzy or look-alike match must be displayed as a possible relationship, not a confirmed identity or ownership link.

A blacklist match is an intelligence indicator only. It is not, by itself, a final determination of fraud.

## Module 6: Passive Website Evidence Capture

Use Playwright in a separately isolated worker.

Capture only publicly accessible content and only when permitted by policy and configuration.

For each capture attempt, record:

- Requested URL.
- Final URL.
- Redirect chain.
- HTTP status.
- Page title.
- Visible text, subject to size limits.
- Capture timestamp with timezone.
- Screenshot.
- SHA-256 screenshot hash.
- SHA-256 extracted text hash.
- Relevant form descriptors without interacting with forms.
- Publicly visible payment-related elements.
- Failure reason, if capture fails.
- Capture worker version and configuration.

Failure codes should include:

- `PAGE_UNAVAILABLE`
- `LOGIN_REQUIRED`
- `PRIVATE_PROFILE`
- `ACCOUNT_SUSPENDED`
- `ACCESS_DENIED`
- `CAPTCHA_OR_BOT_PROTECTION`
- `GEO_BLOCKED`
- `TIMEOUT`
- `DOMAIN_EXPIRED`
- `DNS_FAILURE`
- `TLS_ERROR`
- `SOURCE_UNAVAILABLE`
- `NOT_RUN_OFFLINE`
- `OTHER`

### Mandatory capture safety rules

- Never enter credentials, personal information, OTPs, or payment details.
- Never submit forms.
- Never click payment, purchase, transfer, login, registration, or submit actions.
- Never bypass CAPTCHA, authentication, access controls, or bot protection.
- Never exploit a website or test vulnerabilities.
- Never download executable files.
- Do not execute downloaded content or page scripts outside the isolated browser environment.
- Do not use stealth techniques to evade access controls.
- Stop on authentication walls, CAPTCHA, or access-denied states.
- Apply per-domain rate limits and reasonable timeouts.
- Block local/private network destinations and cloud metadata endpoints to prevent SSRF.
- Restrict network egress to approved destinations and ports.
- Run as a non-root user with read-only filesystem where feasible.
- Do not mount host-sensitive folders into the browser worker.
- Store captured content with access controls and integrity hashes.
- Do not display potentially illegal or harmful content inline by default.

Implement and test SSRF protections, including redirects to localhost, loopback, RFC1918/private IPs, link-local, multicast, and metadata endpoints.

If the safe sandbox cannot be guaranteed in the current environment, disable live capture and provide a clearly labelled synthetic evidence workflow. Do not quietly run an unsafe crawler.

## Module 7: Domain and Infrastructure Intelligence

Collect only available, authorised, and permitted data:

- Registrar.
- Registration and expiry dates.
- Domain status.
- Abuse contact, where available.
- DNS A/AAAA records.
- Nameservers.
- MX records.
- Resolved IPs.
- ASN and hosting organisation.
- CDN/proxy indicators, where available.
- TLS certificate issuer and validity.
- Certificate transparency references, where permitted.
- Historical DNS/IP data only from authorised sources.

For each data point store source, retrieval timestamp, response status, and confidence.

Do not fabricate missing values. Distinguish `NOT_AVAILABLE`, `NOT_QUERIED`, `SOURCE_ERROR`, and `UNKNOWN`.

External enrichment adapters must be feature-flagged and configurable. No unauthorised API keys or data sources.

## Module 8: Payment Intelligence

Analyse publicly visible website text, links, images, and page elements only.

Identify, where visible:

- UPI.
- UPI QR.
- Bank transfer.
- IMPS/NEFT/RTGS references.
- Debit/credit card references.
- Net banking.
- Payment gateway.
- Wallets.
- Cryptocurrency / virtual digital assets.
- Gift cards / vouchers.
- Payment links.
- QR-based payment mechanisms.
- International payment methods.
- Other visible payment methods.

Capture only publicly displayed payment information and the context in which it appears.

### Sixteen payment red-flag categories

Implement each as a separate, configurable, independently logged rule:

1. Anonymous fund transfer mechanism.
2. Payment instructions to a personal/individual bank account.
3. Payment to an unrelated third-party account.
4. UPI ID inconsistent with claimed business/entity.
5. Multiple unrelated UPI IDs/accounts.
6. Payment link redirecting to unknown/suspicious domain.
7. Suspicious or unidentified payment gateway.
8. Illegal/unauthorised gateway integration indicator requiring verification.
9. Payment gateway/domain mismatch.
10. Payment page hosted on a different suspicious domain.
11. Cryptocurrency-only or difficult-to-trace payment request.
12. Gift-card/voucher payment request.
13. QR code with unidentified beneficiary information.
14. Payment method inconsistent with claimed business.
15. Repeated changes in payment identifiers.
16. Payment details embedded in images/text rather than a recognised payment interface.

Important: some red flags cannot be conclusively determined from passive public inspection. Use statuses such as `OBSERVED`, `POSSIBLE`, `REQUIRES_VERIFICATION`, and `NOT_ESTABLISHED`. Do not label a gateway illegal merely because it is unfamiliar.

Never initiate a payment or transaction.

## Module 9: Explainable Risk Scoring

Build two distinct scores:

1. Payment Risk Score.
2. Overall Website Risk / Red-Flag Score.

Use versioned YAML rule configuration. Administrators can manage rules through a controlled UI, but changes must be validated and audited.

Every score must show:

- Number of red flags detected.
- Number of applicable criteria.
- Weighted score.
- Total possible applicable weight.
- Percentage.
- Risk level.
- Each triggered rule.
- Rule code and category.
- Weight.
- Evidence reference.
- Explanation.
- Verification status.
- Rule-set version.

Use a documented and mathematically consistent formula:

`risk_percentage = min(100, (sum(triggered_rule_weight × category_weight) / sum(applicable_rule_weight × category_weight)) × 100)`

If there are no applicable criteria, return `NOT_ASSESSED`, not zero risk.

Suggested configurable thresholds:

- Low: 0 to below 25
- Medium: 25 to below 50
- High: 50 to below 75
- Critical: 75 to 100

These are initial configuration values, not official police policy. Mark them as **Initial demonstration thresholds. Requires authorised approval**.

Do not treat every indicator as equally reliable. Provide evidence confidence separately from risk weight. Missing data must not be scored as a clean result.

Do not use an LLM to calculate the final score. Rules calculate the score. AI may explain the evidence, but the explanation must not alter the calculation.

## Module 10: Website and Fraud Classification

Create a hybrid recommendation engine using:

1. Deterministic features and rules.
2. Similarity against reviewed examples, if available.
3. Optional local LLM recommendation.

Supported categories include:

- Phishing website.
- Fake website.
- Impersonation website.
- Fake government website.
- Fake banking/financial website.
- Fake investment/trading website.
- Fake loan website.
- Fake job/recruitment website.
- Fake e-commerce/shopping website.
- Fake customer-care/support website.
- Fake service-provider website.
- Fake social-media/login page.
- Malware/malicious download website.
- Scam/fraud landing page.
- Gambling/betting-related website.
- Illegal-content website.
- Fraudulent payment website.
- Cryptocurrency/virtual-asset scam website.
- Other cyber-fraud website.
- Suspicious website, category undetermined.
- Benign/legitimate website.

For every recommendation, return:

- Recommended category.
- Confidence.
- Supporting evidence references.
- Relevant features and rules.
- Explanation.
- Contradictory evidence.
- Missing information.
- Model and prompt version, if LLM was used.

Never infer that a person owns or operates a website based only on a shared IP, payment ID, phone number, or similarity score.

## Module 11: Mandatory Human Verification

This is a core control, not an optional feature.

Authorised reviewers must be able to:

- Accept AI recommendation.
- Reject AI recommendation.
- Modify category.
- Select another category.
- Mark `REQUIRES_FURTHER_EXAMINATION`.
- Mark `BENIGN_FALSE_POSITIVE`.
- Confirm or reject individual red flags.
- Add remarks.
- Attach supporting evidence references.
- Record reviewer identity and timestamp.

Keep AI recommendation and human-confirmed outcome as separate fields.

A record cannot be marked finally confirmed without an authorised reviewer and a recorded action.

For sensitive actions, apply supervisor approval if configured by the authority. Do not invent the approval hierarchy. Make it configurable and mark it for official confirmation.

## Module 12: Draft Notice Generator

Generate draft DOCX and PDF documents based only on human-verified records.

The source documents refer to draft notices under IT Act Section 79(3)(b). Implement this as a configurable template workflow, not as a legal conclusion.

Controls:

- Do not generate a notice from a pending or rejected classification.
- Require verified category and evidence manifest.
- Include source complaint references.
- Include requested URL and final URL.
- Include capture time and screenshot hash.
- Include relevant payment findings.
- Include blacklist/intelligence source and date where applicable.
- Include human reviewer and verification timestamp.
- Include generator identity and generation timestamp.
- Include a draft watermark/status.
- Preserve the generated document hash.
- Log generation and download events.

Provide templates for the categories listed in the source blueprint, but label all templates **Draft for authorised legal review**.

Do not invent legal grounds, statutory language, competent authority, recipient details, or mandatory notice fields. Use clearly marked fields such as `[REQUIRES LEGAL REVIEW]` where official inputs are missing.

The application must not automatically send, file, or submit a notice to any authority, intermediary, platform, or website.

## Module 13: Periodic Monitoring and Alerts

Allow an authorised user to add a verified or reviewable domain to monitoring.

Monitor configured data points where permitted:

- IP changes.
- DNS changes.
- Hosting changes.
- Registrar changes, where available.
- TLS certificate changes.
- Website content changes.
- Payment gateway changes.
- Payment identifier changes.
- Newly identified related domains.
- Blacklist status changes.
- Website availability changes.

Requirements:

- Scheduler is configurable.
- No aggressive polling.
- Per-domain rate limits.
- Store every monitoring run.
- Compare current and previous snapshots.
- Show exactly what changed.
- Preserve source and timestamp.
- Generate alerts based on configurable severity.
- Monitoring must stop or pause when a source is blocked or access is prohibited.
- Do not represent a failed monitoring run as evidence that no change occurred.

## Module 14: Reports and Exports

Provide:

- Complaint batch summary.
- Indicator inventory.
- Domain dossier.
- Website evidence report.
- Payment intelligence report.
- Risk assessment report.
- Human verification report.
- Monitoring change report.
- Audit activity report.

Support CSV and XLSX exports with filters.

Exports must:

- Include generation timestamp and user.
- Include source record IDs.
- Preserve risk rule versions.
- Avoid formula injection in spreadsheet cells.
- Respect user permissions and data sensitivity.
- Log export activity.

---

# 6. Data Model

Design a normalised SQLite schema with migrations. At minimum, include:

- `users`
- `roles`
- `user_roles`
- `import_batches`
- `complaints`
- `complaint_source_rows`
- `indicators`
- `indicator_occurrences`
- `domains`
- `domain_intelligence`
- `intelligence_sources`
- `correlation_matches`
- `website_captures`
- `capture_redirects`
- `evidence_files`
- `payment_findings`
- `red_flag_rules`
- `red_flag_observations`
- `scoring_config_versions`
- `risk_assessments`
- `risk_assessment_flags`
- `classification_recommendations`
- `human_verifications`
- `notice_templates`
- `generated_notices`
- `monitoring_targets`
- `monitor_runs`
- `monitor_changes`
- `alerts`
- `audit_events`
- `application_settings`
- `model_registry`

Every evidence-related record must have source references and timestamps.

Use UUIDs or stable opaque IDs for application entities. Do not use sequential IDs as public identifiers.

## Evidence integrity

- Hash original uploaded files before processing.
- Hash screenshots and extracted text.
- Hash generated reports.
- Preserve original evidence files as read-only.
- Store evidence metadata separately from evidence bytes.
- Record file size, MIME type, hash algorithm, hash, capture time, and uploader/worker.
- Use append-only audit events.
- Implement hash chaining for audit records where feasible.
- Document that SHA-256 proves file integrity relative to the recorded hash, not the truth or origin of the content.
- Do not claim legal admissibility solely because a file has a hash.

For the SQLite pilot, store evidence under a controlled local data directory, outside the web root. Use restrictive filesystem permissions and encryption at rest where supported by the deployment environment. Document backup and key-management requirements.

---

# 7. UI and User Experience

Build a professional, restrained government-facing interface.

## Visual direction

- Light background.
- High contrast.
- Neutral grey surfaces.
- Dark readable text.
- Yellow/black accents for operational highlights.
- Red only for warnings and high-risk alerts.
- Green for verified/benign states.
- Avoid decorative gradients, excessive animation, neon colours, and consumer-style cards.
- Use consistent typography, spacing, labels, and status badges.
- Responsive desktop-first layout, with tablet support.

## Main navigation

1. Overview
2. NCRP Imports
3. Complaints
4. Indicators
5. Domains & Intelligence
6. Website Evidence
7. Payment Intelligence
8. Risk Assessments
9. Human Verification
10. Notices
11. Monitoring & Alerts
12. Reports & Exports
13. Audit Trail
14. Administration
15. About / Help

## Key screens

### Dashboard
Operational metrics, queue status, alerts, and recent activity.

### Import screen
File upload, field mapping, validation preview, import summary, rejected rows.

### Complaint detail
Original narrative, suspect details, extracted indicators, source spans, and related records.

### Indicator explorer
Search, filters, deduplication, status, source complaint, and correlation results.

### Domain dossier
Domain details, infrastructure, capture history, payment findings, risk breakdown, classification, and related indicators.

### Evidence viewer
Screenshot, URL, final URL, capture time, hashes, failure state, and access controls.

### Risk assessment
Score calculation, rule-by-rule evidence, applicable criteria, weights, and version.

### Human verification
AI recommendation beside reviewer decision, remarks, evidence, and action history.

### Notice builder
Verified data preview, template selection, draft generation, watermark, and download.

### Monitoring
Targets, schedules, change history, and alerts.

### Public information page
Purpose, scope, safeguards, limitations, and prototype status only. No access to restricted operational data.

## Accessibility

- Keyboard navigation.
- Visible focus states.
- Labelled form fields.
- Accessible contrast.
- Semantic HTML.
- Screen-reader-friendly status messages.
- Do not rely on colour alone to communicate risk or status.

---

# 8. Security, Privacy and Governance

Treat all complaint, suspect, domain, and evidence data as sensitive.

Mandatory controls:

- Backend-enforced role-based access control.
- Secure password hashing if local credentials are used.
- Session/token security appropriate to local deployment.
- CSRF protection where applicable.
- Input validation and output encoding.
- File upload limits and content validation.
- Path traversal protection.
- SSRF protection for all URL analysis.
- SQL injection protection through parameterised ORM queries.
- XSS protection, including sanitisation of captured webpage text.
- No secrets in source code.
- No sensitive information in application logs.
- Restrict evidence access and downloads.
- Audit login, import, view of restricted records where required, update, verification, notice generation, export, configuration changes, and administrative actions.
- Backup and restore procedure.
- Retention and deletion policy configurable only by authorised administrators.
- Secure error handling without exposing stack traces to users.
- Dependency scanning and pinned dependency versions.
- Security tests for upload, access control, SSRF, and injection.

Do not upload complaint or evidence data to external AI services.

Do not train or fine-tune models on complaint data by default.

Do not use personal data for unrelated profiling.

Do not expose suspect identities or case records on the public information page.

Before any real deployment, require formal review of:
- Data access authority.
- Legal basis for processing.
- Permitted external intelligence sources.
- Website capture authority and operational policy.
- Role and approval matrix.
- Retention period.
- Evidence handling and disclosure process.
- Notice templates and statutory interpretation.
- Hosting, network segmentation, encryption, and backup controls.

Display a clear disclaimer: **The application provides intelligence support only. It does not determine guilt, establish ownership, or replace investigation, legal review, or authorised human decision-making.**

---

# 9. AI/ML Engineering Requirements

Build AI as bounded, inspectable services.

## Extraction

- Prefer deterministic patterns for structured indicators.
- Use NLP for context.
- Use local LLM only for ambiguous context.
- Validate all outputs.
- Keep source spans.
- Track model and prompt versions.

## Classification

- Use rules and observable features first.
- Use similarity only as supporting evidence.
- Use local LLM as recommendation.
- Return structured output.
- Require evidence references.
- Include uncertainty and contradictory evidence.
- Never auto-finalise a classification.

## Explainability

For each AI output, expose:
- Input evidence references.
- Features used.
- Rules triggered.
- Model name/version.
- Prompt/config version.
- Confidence and limitations.
- Human review state.

## Evaluation

Create a labelled synthetic evaluation dataset covering:
- URLs and bare domains.
- UPI identifiers.
- Phone numbers.
- Email addresses.
- Telegram, WhatsApp, Instagram, and Facebook references.
- Defanged and spaced URLs.
- Tamil-English mixed narratives.
- False positives and ambiguous text.

Measure precision, recall, F1, false-positive rate, and per-indicator performance.

Do not claim a target such as 90% extraction recall until it has been measured on a documented gold dataset. Provide a test report with dataset size, labels, metrics, and limitations.

---

# 10. API Design

Use versioned REST APIs under `/api/v1`.

At minimum provide endpoints for:

- Authentication and current user.
- Dashboard metrics.
- Import batches and upload.
- Complaint list/detail.
- Indicator list/detail/search.
- Domain list/detail.
- Correlation results.
- Capture jobs and capture results.
- Domain enrichment jobs.
- Payment findings.
- Risk assessments and score explanation.
- Classification recommendations.
- Human verification actions.
- Notice draft generation and download.
- Monitoring targets, runs, and alerts.
- Reports and exports.
- Audit events.
- Admin users, rules, sources, and settings.

Requirements:

- Pydantic request and response schemas.
- Consistent error format.
- Pagination.
- Filtering and sorting.
- Permission checks.
- Idempotency for job-creation endpoints where appropriate.
- OpenAPI documentation.
- No endpoint should return unrestricted raw sensitive data to unauthorised roles.

---

# 11. Suggested Repository Structure

Adapt to the existing repository if one exists. Do not overwrite unrelated work.

```text
cyber-patrolling-intelligence/
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── docker-compose.yml
├── docs/
│   ├── SYSTEM_OVERVIEW.md
│   ├── ARCHITECTURE.md
│   ├── DATA_DICTIONARY.md
│   ├── API_GUIDE.md
│   ├── SECURITY_AND_PRIVACY.md
│   ├── EVIDENCE_HANDLING.md
│   ├── AI_MODEL_CARD.md
│   ├── SCORING_METHODOLOGY.md
│   ├── USER_GUIDE_OFFICER.md
│   ├── USER_GUIDE_ADMIN.md
│   ├── PUBLIC_PURPOSE_AND_LIMITATIONS.md
│   ├── DECISIONS_AND_ASSUMPTIONS.md
│   ├── DEPLOYMENT_GUIDE.md
│   └── TEST_AND_ACCEPTANCE_REPORT.md
├── backend/
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   │   ├── ingestion/
│   │   │   ├── extraction/
│   │   │   ├── correlation/
│   │   │   ├── enrichment/
│   │   │   ├── capture/
│   │   │   ├── payment/
│   │   │   ├── scoring/
│   │   │   ├── classification/
│   │   │   ├── verification/
│   │   │   ├── notices/
│   │   │   ├── monitoring/
│   │   │   └── reporting/
│   │   └── workers/
│   ├── scoring_rules/
│   ├── templates/
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── utils/
│   └── tests/
├── data/
│   ├── demo/
│   ├── database/
│   └── evidence/
└── scripts/
```

Do not commit real complaint files, evidence, secrets, local databases, or generated reports.

---

# 12. SDLC and Implementation Sequence

Implement in phases. Each phase must be runnable and testable before moving to the next.

## Phase 0: Repository and requirements assessment

1. Inspect the repository and existing files.
2. Read all supplied source documents.
3. Identify existing code, dependencies, and reusable components.
4. Create a requirements traceability matrix.
5. Record ambiguities and assumptions.
6. Produce architecture and data-flow diagrams.
7. Present a concise implementation plan before major code changes.

**Deliverables:**
- `docs/SYSTEM_OVERVIEW.md`
- `docs/ARCHITECTURE.md`
- `docs/DECISIONS_AND_ASSUMPTIONS.md`
- `docs/REQUIREMENTS_TRACEABILITY.md`

## Phase 1: Foundation

1. Create React + TypeScript + Vite frontend.
2. Create FastAPI backend.
3. Configure SQLite, SQLAlchemy, and Alembic.
4. Implement health endpoint.
5. Implement authentication and role permissions.
6. Implement audit-event foundation.
7. Add synthetic demo data.
8. Build navigation, dashboard shell, and public purpose page.

**Acceptance:** application starts locally; database migration works; demo login works; role permissions are enforced by backend.

## Phase 2: NCRP ingestion and complaint management

1. Implement CSV/XLSX upload.
2. Implement file hashing.
3. Implement column mapping and validation.
4. Implement import batch and row-level outcomes.
5. Build complaint list/detail pages.
6. Add import and complaint tests.

**Acceptance:** synthetic test file imports with no silent row loss; rejected rows show reasons; source file hash is stored.

## Phase 3: Indicator extraction

1. Implement regex extraction.
2. Implement NLP/context extraction.
3. Add optional Ollama structured extraction.
4. Implement merge, deduplication, normalisation, and source spans.
5. Build indicator explorer.
6. Create multilingual synthetic test cases.

**Acceptance:** every indicator links to a complaint and source occurrence; extraction metrics are reported.

## Phase 4: Local intelligence correlation

1. Implement domain normalisation.
2. Implement exact and fuzzy matching.
3. Implement status labels.
4. Implement local blacklist/whitelist management.
5. Implement source and confidence display.
6. Build domain dossier and correlation UI.

**Acceptance:** all matches show their source and match rationale; similarity never appears as a confirmed identity link.

## Phase 5: Passive capture and domain enrichment

1. Implement safe capture worker in isolation.
2. Implement SSRF protections and egress policy.
3. Implement screenshot and text hashing.
4. Implement structured failure codes.
5. Implement optional RDAP/DNS/TLS/ASN adapters.
6. Add network-disabled tests.
7. Build evidence viewer.

**Acceptance:** no form submissions, credential entry, payment, CAPTCHA bypass, or active probing; unsafe destinations are blocked; failed captures are recorded accurately.

## Phase 6: Payment intelligence and risk scoring

1. Implement payment-mode extraction.
2. Implement sixteen independent payment red-flag rules.
3. Implement versioned YAML rule configuration.
4. Implement safe rule evaluation.
5. Implement payment and website risk calculations.
6. Build score explanation UI and admin rule configuration.

**Acceptance:** each score can be recomputed from stored rules and evidence; score breakdown is visible; no-applicable-criteria returns `NOT_ASSESSED`.

## Phase 7: AI classification and human verification

1. Implement rules/features-based recommendation.
2. Add optional similarity and local LLM.
3. Add evidence-backed rationale.
4. Implement human verification workflow.
5. Add role and audit checks.
6. Build review queue.

**Acceptance:** AI cannot finalise classification; every human action is attributable and timestamped.

## Phase 8: Draft notices

1. Implement category templates.
2. Implement evidence manifest.
3. Implement DOCX/PDF generation.
4. Add draft watermark and legal review labels.
5. Enforce verified-record precondition.
6. Add generation hash and audit event.

**Acceptance:** pending/rejected records cannot generate notices; generated drafts do not auto-submit or send.

## Phase 9: Monitoring, alerts and reporting

1. Implement monitoring targets.
2. Implement scheduled checks.
3. Implement change comparison.
4. Implement alert rules.
5. Implement CSV/XLSX exports.
6. Add spreadsheet formula-injection protection.
7. Build monitoring and reporting pages.

**Acceptance:** changes show old/new values, source, time, and monitoring run; failed checks are not treated as no-change results.

## Phase 10: Hardening and handover

1. Run unit, integration, frontend, and end-to-end tests.
2. Run security tests.
3. Validate role permissions.
4. Validate evidence integrity.
5. Test offline mode.
6. Test backup/restore.
7. Run performance tests on synthetic datasets.
8. Produce deployment and user documentation.
9. Produce known limitations and open risks.
10. Prepare a government/police review demonstration using synthetic data.

---

# 13. Quality and Acceptance Criteria

Do not declare the project complete until the following are demonstrated.

## Functional

- XLSX/CSV ingestion works.
- No silent row drops.
- Indicator extraction is source-traceable.
- Duplicate and normalised indicators are handled correctly.
- Intelligence matches show source and confidence.
- Website capture stores final URL, timestamp, status, screenshot, and hash where capture succeeds.
- Failed captures have precise failure codes.
- Domain intelligence distinguishes unavailable from not found.
- Sixteen payment red flags are independently evaluated.
- Risk scoring is explainable and configurable.
- AI classification remains a recommendation.
- Human verification is mandatory.
- Notice generation requires verified data.
- Monitoring records changes and failures.
- CSV/XLSX exports work.
- Public purpose page does not expose restricted data.

## Security

- No credential entry or payment actions.
- No form submissions.
- No CAPTCHA/authentication bypass.
- SSRF controls tested.
- Role permissions enforced server-side.
- File upload validation tested.
- Audit events recorded.
- Evidence hashes verified.
- No secrets or sensitive test data committed.
- No complaint data sent to external LLMs.

## Quality

- Type checking passes.
- Linting passes.
- Backend unit and integration tests pass.
- Frontend tests pass.
- Critical end-to-end flows pass.
- Database migrations work from a clean database.
- Error states are handled.
- No dead buttons or fake integrations.
- No critical TODO placeholders in delivered flows.

Performance targets must be measured and reported. Do not claim the original aspirational throughput targets unless tested in the actual deployment environment.

---

# 14. Demonstration Mode and Sample Data

Create a safe demonstration mode with synthetic records only.

Include representative examples such as:

- A complaint containing a suspicious URL.
- A complaint containing a Telegram handle.
- A complaint containing a WhatsApp contact.
- A complaint containing a UPI ID.
- A repeated domain across multiple synthetic complaints.
- A domain marked as previously reported in the demo intelligence DB.
- A mock website capture result.
- A failed capture due to CAPTCHA.
- A sample payment red flag.
- A sample high-risk assessment.
- A benign/false-positive example.
- A sample draft notice clearly watermarked **DEMO – NOT FOR OFFICIAL USE**.

All mock results must be labelled as synthetic. Do not make fake external calls and display them as real.

---

# 15. Documentation Required for Police and Government Review

Write documentation in clear, formal, non-promotional language.

The application must include:

1. **Executive Overview**
   - Problem statement.
   - Purpose.
   - Intended users.
   - Expected operational value.
   - Scope and exclusions.

2. **System Architecture**
   - Frontend, backend, database, AI, capture, evidence, and monitoring layers.
   - Component responsibilities.
   - Data-flow diagram.
   - Deployment diagram.

3. **Operational Workflow**
   - Import to extraction.
   - Correlation and enrichment.
   - Evidence capture.
   - Payment analysis.
   - Scoring and classification.
   - Human verification.
   - Draft notice.
   - Monitoring.

4. **AI/ML Transparency**
   - Where AI is used.
   - Where deterministic rules are used.
   - Model details and versions.
   - Confidence limitations.
   - False-positive risks.
   - Human control points.

5. **Security and Privacy**
   - Data classification.
   - Access controls.
   - Evidence protection.
   - Network controls.
   - Retention and deletion configuration.
   - Audit.

6. **Legal and Governance Review Checklist**
   - Explicitly list matters requiring official Legal Cell / competent authority review.
   - Do not state that legal compliance is already established.

7. **User Manuals**
   - Officer.
   - Analyst/reviewer.
   - Supervisor.
   - Administrator.

8. **Known Limitations**
   - SQLite pilot concurrency limits.
   - Offline enrichment limitations.
   - Website capture failure conditions.
   - NLP/LLM accuracy limitations.
   - Incomplete or stale intelligence sources.
   - Need for authorised source access.
   - Need for legal and operational approval.

9. **Test and Acceptance Report**
   - Test cases.
   - Results.
   - Coverage.
   - Performance measurements.
   - Security test outcomes.
   - Known defects.

---

# 16. Antigravity Execution Protocol

Follow this protocol strictly.

## Step 1: Inspect, do not immediately code

- List the repository structure.
- Read README and configuration files.
- Identify the current stack.
- Identify existing implemented features.
- Identify missing or broken features.
- Read the supplied source documents.
- Do not overwrite existing working code.

## Step 2: Present the implementation plan

Before major implementation, provide:

- Current repository assessment.
- Proposed architecture.
- SQLite data model.
- Module breakdown.
- Security risks.
- Phased plan.
- Files expected to be created or changed.
- Assumptions requiring confirmation.

Wait for approval before a broad refactor or destructive change. You may make safe, additive documentation or test improvements if they do not alter existing behaviour.

## Step 3: Implement phase by phase

For each phase:

1. State the goal.
2. List files to be created/changed.
3. Implement the complete feature.
4. Run relevant tests.
5. Fix failures.
6. Report test results.
7. Identify remaining risks.
8. Update documentation.
9. Stop and request approval before proceeding to a phase that introduces material security, legal, network, or data-handling changes.

## Step 4: No fake completion

Never say a feature is complete unless it is implemented and tested.

If a real external integration is unavailable:
- Implement a clear adapter interface.
- Provide a disabled state.
- Explain the required credentials/authorisation.
- Use synthetic data only in demo mode.
- Do not label the integration as live.

## Step 5: Final delivery report

At completion, provide:

- Implemented modules.
- Architecture summary.
- Technology versions.
- Database and migration details.
- How to run locally.
- Demo credentials only if safe and explicitly documented.
- Tests run and results.
- Security controls implemented.
- Features disabled pending official approval.
- Known limitations.
- Open decisions for police/government review.
- Exact file paths for key documentation.

---

# 17. Definition of Done

The project is ready for a controlled technical review when:

- The application starts locally from documented instructions.
- React frontend and FastAPI backend communicate correctly.
- SQLite schema and migrations are stable.
- Synthetic NCRP import works.
- Indicator extraction is traceable.
- Local intelligence correlation works.
- Passive capture is either safely implemented or explicitly disabled.
- Payment intelligence and scoring are explainable.
- AI classification is clearly advisory.
- Human verification is enforced.
- Draft notice generation is gated by verified records.
- Monitoring and exports work within configured capabilities.
- Audit and evidence integrity controls work.
- Public purpose and limitations are clearly presented.
- Documentation is complete enough for police, government, legal, and technical reviewers.
- No fake live integrations or unsupported claims remain.

**Final instruction:** Build a reliable, secure, transparent and reviewable public-sector decision-support application. Prioritise evidence provenance, explainability, human authority, safe passive collection, and honest disclosure of limitations over visual polish or claims of advanced AI capability.
