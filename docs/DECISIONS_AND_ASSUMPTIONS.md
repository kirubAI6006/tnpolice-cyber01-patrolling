# Decisions & Assumptions

| # | Decision | Reason |
|---|---|---|
| D1 | React 19 + Vite + Tailwind v4 frontend | Spec + user default stack |
| D2 | Mobile/tablet responsive beyond spec's "desktop-first + tablet" | User request; field officers on phones |
| D3 | SQLite pilot, `create_all` until Alembic baseline added | Fast foundation; Alembic in next sprint |
| D4 | PBKDF2 via stdlib instead of bcrypt/argon2 | Zero native deps; meets OWASP iteration guidance |
| D5 | Capture + enrichment disabled by default | Spec §4 network decision |
| D6 | Approval hierarchy configurable, not hard-coded | Spec M11: do not invent |
| D7 | NCRP field mapping via config dict with common header aliases | NCRP headers vary; do not invent fields |
| D8 | Bearer token in sessionStorage | Local deployment; cleared on tab close |

## Assumptions (need official confirmation)
- NCRP export includes a narrative column similar to "Crime Additional Information".
- Four roles suffice for pilot.
- Thresholds 25/50/75 are demonstration only.
- Notice templates require legal authoring.
