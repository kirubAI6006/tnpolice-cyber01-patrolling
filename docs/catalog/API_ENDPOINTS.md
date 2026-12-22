# API Endpoints (`/api/v1`)

OpenAPI live at `http://localhost:8000/docs`. Auth: `Authorization: Bearer <jwt>`.
Roles: O=Officer, A=Analyst, S=Supervisor, AD=Admin.

| Method | Path | Purpose | Roles | Frontend caller | Status |
|---|---|---|---|---|---|
| POST | `/auth/login` | Get JWT | public | `features/auth/LoginPage` | ✅ |
| GET | `/auth/me` | Current user + roles | any | `AuthProvider` | ✅ |
| GET | `/dashboard/metrics` | All dashboard counts from DB | any | `pages/Dashboard` | ✅ |
| GET | `/imports` | List batches | O,A,S,AD | `pages/Imports` | ✅ |
| POST | `/imports` | Upload CSV/XLSX (multipart) | O,AD | `pages/Imports` | ✅ |
| GET | `/imports/{id}` | Batch summary + rejected rows | O,A,S,AD | `pages/Imports` | ✅ |
| GET | `/complaints` | Paged list, `?batch_id&q` | any | `pages/Complaints` | ✅ |
| GET | `/complaints/{id}` | Detail + occurrences (spans) | any | `pages/ComplaintDetail` | ✅ |
| GET | `/indicators` | Paged, `?type&intel_status&review_status&q` | any | `pages/Indicators` | ✅ |
| GET | `/indicators/{id}` | Detail + occurrences + correlations | any | `pages/Indicators` | ✅ |
| POST | `/indicators/{id}/correlate` | Run correlation | O,A | Indicator drawer | ✅ |
| GET | `/domains` | Domain list | any | `pages/Domains` | ✅ |
| POST | `/captures` | Queue passive capture (SSRF checked) | O,A | `pages/Evidence` | 🟡 returns `NOT_RUN_OFFLINE` when network disabled |
| GET | `/captures` | List captures | any | `pages/Evidence` | ✅ |
| POST | `/risk/assess` | Score target with observations | A,AD | `pages/Risk` | ✅ |
| GET | `/risk` | List assessments | any | `pages/Risk` | ✅ |
| GET | `/risk/{id}` | Rule-by-rule explanation | any | `pages/Risk` | ✅ |
| GET | `/risk/rules` | Active YAML rule set | any | `pages/Risk`, Admin | ✅ |
| POST | `/classifications` | Create rule-based recommendation | O,A | Verification | ✅ |
| GET | `/verifications/queue` | Pending recommendations | A,S | `pages/Verification` | ✅ |
| POST | `/verifications` | Record reviewer action | A,S | `pages/Verification` | ✅ |
| POST | `/notices` | Generate draft (verified only) | S | `pages/Notices` | ⬜ 501 |
| GET | `/monitoring/targets` | Targets | any | `pages/Monitoring` | ⬜ |
| GET | `/alerts` | Alerts | any | `pages/Monitoring` | ✅ (empty until scheduler) |
| GET | `/reports/indicators.csv` | Safe CSV export (audited) | A,S,AD | `pages/Reports` | ✅ |
| GET | `/audit` | Paged audit events | S,AD | `pages/Audit` | ✅ |
| GET | `/audit/verify` | Verify hash chain | S,AD | `pages/Audit` | ✅ |
| GET | `/admin/users` | Users | AD | `pages/Admin` | ✅ |
| GET | `/admin/settings` | Settings | AD | `pages/Admin` | ✅ |
| GET | `/health` | Liveness + flags | public | — | ✅ |

## Error format
```json
{"error": {"code": "FORBIDDEN", "message": "Role ANALYST required", "details": {}}}
```

## Sample: upload
```bash
curl -H "Authorization: Bearer $T" -F file=@data/demo/ncrp_sample.csv http://localhost:8000/api/v1/imports
```
