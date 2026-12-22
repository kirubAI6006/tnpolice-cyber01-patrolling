# Requirements Traceability Matrix

| Req (spec module) | Backend | API | Frontend | Test | Status |
|---|---|---|---|---|---|
| M1 Auth & RBAC | `auth/security.py`, `auth/deps.py` | `/auth/login`, `/auth/me` | `features/auth` | `test_auth.py` | ✅ |
| M2 Dashboard | `api/v1/dashboard.py` | `/dashboard/metrics` | `pages/Dashboard` | `test_api.py` | ✅ |
| M3 NCRP ingestion | `services/ingestion/importer.py` | `/imports` | `pages/Imports` | `test_ingestion.py` | ✅ |
| M4 Extraction | `services/extraction/rules.py` | `/indicators` | `pages/Indicators` | `test_extraction.py` | 🟡 L1 only |
| M5 Correlation | `services/correlation/matcher.py` | `/indicators/{id}/correlations` | Indicator detail | `test_correlation.py` | 🟡 |
| M6 Capture | `services/capture/ssrf.py` | `/captures` (501 until worker) | `pages/Evidence` | `test_ssrf.py` | 🟡 |
| M7 Domain intel | `models/domain.py` | `/domains` | `pages/Domains` | — | ⬜ |
| M8 Payment | `scoring_rules/payment_v1.yaml` | `/risk` | `pages/Payment` | `test_scoring.py` | 🟡 |
| M9 Scoring | `services/scoring/engine.py` | `/risk/assess` | `pages/Risk` | `test_scoring.py` | ✅ |
| M10 Classification | `services/classification/rules.py` | `/classifications` | Verification page | — | 🟡 |
| M11 Human verification | `api/v1/verification.py` | `/verifications` | `pages/Verification` | `test_api.py` | ✅ |
| M12 Notices | — | — | `pages/Notices` | — | ⬜ |
| M13 Monitoring | `models/monitoring.py` | — | `pages/Monitoring` | — | ⬜ |
| M14 Reports | `services/reporting/export.py` | `/reports/indicators.csv` | `pages/Reports` | `test_export.py` | 🟡 |
| Audit chain | `services/audit.py` | `/audit`, `/audit/verify` | `pages/Audit` | `test_audit.py` | ✅ |
