# Test Strategy

| Level | Tool | Scope | Location |
|---|---|---|---|
| Unit (BE) | pytest | extraction, scoring formula, SSRF, audit chain, export guard | `backend/tests/` |
| API | pytest + httpx TestClient | auth, RBAC denial, import, verification | `backend/tests/test_api.py` |
| Unit (FE) | Vitest + RTL | components, formatters | `frontend/src/**/*.test.tsx` |
| E2E | Playwright | login → import → verify flow; mobile viewport 390×844 | `frontend/tests/e2e/` (pending) |
| AI eval | custom script | P/R/F1 per indicator type on gold set | `backend/tests/gold/` |
| Security | pytest | upload limits, path traversal, SSRF redirects, SQLi strings, formula injection | `backend/tests/` |
| A11y | axe via Playwright | contrast, labels, focus | pending |

## Mandatory security cases
- RBAC: officer cannot call admin endpoints (403).
- SSRF: `127.0.0.1`, `localhost`, `10.x`, `192.168.x`, `169.254.169.254`, `[::1]`, multicast → blocked.
- Upload: wrong extension, oversize → 400/413.
- Export: cells starting `= + - @` prefixed with `'`.
- Scoring: zero applicable → `NOT_ASSESSED`.

## Responsive checks
Viewports: 360, 390, 768, 1024, 1440. No horizontal scroll; tables collapse to cards < 768px; tap targets ≥ 44px.
