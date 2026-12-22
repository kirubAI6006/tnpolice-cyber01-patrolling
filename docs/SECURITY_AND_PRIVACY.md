# Security & Privacy

| Control | Implementation | Status |
|---|---|---|
| Backend RBAC | `require_roles()` FastAPI dependency on every router | ✅ |
| Password hashing | PBKDF2-HMAC-SHA256, 310k iterations, per-user salt | ✅ |
| Tokens | JWT HS256, 8h expiry, `SECRET_KEY` from env | ✅ |
| CSRF | Bearer tokens (no cookies) → CSRF N/A; revisit if cookies adopted | ✅ |
| Upload validation | extension allowlist (.csv/.xlsx), size limit, row limit, openpyxl `read_only`, no macros (.xlsm rejected) | ✅ |
| Path traversal | Stored names are UUIDs; original name kept as metadata only | ✅ |
| SSRF | Scheme allowlist, DNS resolve, block loopback/private/link-local/multicast/reserved/metadata; re-check each redirect | ✅ guard |
| SQLi | SQLAlchemy parameterised queries only | ✅ |
| XSS | React escaping; captured HTML never rendered | ✅ |
| Formula injection | Export cells beginning `= + - @ \t \r` prefixed `'` | ✅ |
| Error handling | Global handler → generic error JSON, no stack | ✅ |
| Logging | No narrative/suspect data in logs | ✅ |
| Audit | Append-only, SHA-256 hash chain, verify endpoint | ✅ |
| Secrets | `.env` git-ignored; `.env.example` only | ✅ |
| Dependency scan | `pip-audit`, `npm audit` in CI | ⬜ |
| Encryption at rest | Deployment-level (LUKS/FileVault/BitLocker) | doc |

## Privacy rules
No external AI uploads. No training on complaint data. No unrelated profiling. Public page shows no case data.

> **The application provides intelligence support only. It does not determine guilt, establish ownership, or replace investigation, legal review, or authorised human decision-making.**
