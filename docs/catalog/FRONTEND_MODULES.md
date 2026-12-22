# Frontend Modules & Screens

| # | Nav item | Route | Page file | API used | Mobile behaviour | Status |
|---|---|---|---|---|---|---|
| — | Login | `/login` | `features/auth/LoginPage.tsx` | `/auth/login` | Single column | ✅ |
| 1 | Overview | `/` | `pages/Dashboard.tsx` | `/dashboard/metrics` | 2-col metric grid | ✅ |
| 2 | NCRP Imports | `/imports` | `pages/Imports.tsx` | `/imports` | Upload full width, rows as cards | ✅ |
| 3 | Complaints | `/complaints`, `/complaints/:id` | `pages/Complaints.tsx`, `pages/ComplaintDetail.tsx` | `/complaints` | Cards; spans highlighted | ✅ |
| 4 | Indicators | `/indicators` | `pages/Indicators.tsx` | `/indicators` | Filter chips scroll; cards | ✅ |
| 5 | Domains & Intelligence | `/domains` | `pages/Domains.tsx` | `/domains` | Cards | 🟡 |
| 6 | Website Evidence | `/evidence` | `pages/Evidence.tsx` | `/captures` | Cards | 🟡 |
| 7 | Payment Intelligence | `/payment` | `pages/Placeholder` | — | — | ⬜ |
| 8 | Risk Assessments | `/risk` | `pages/Risk.tsx` | `/risk`, `/risk/rules` | Rule list stacked | ✅ |
| 9 | Human Verification | `/verification` | `pages/Verification.tsx` | `/verifications/*` | Decision form below evidence | ✅ |
| 10 | Notices | `/notices` | `pages/Placeholder` | — | — | ⬜ |
| 11 | Monitoring & Alerts | `/monitoring` | `pages/Placeholder` | `/alerts` | — | ⬜ |
| 12 | Reports & Exports | `/reports` | `pages/Reports.tsx` | `/reports/*.csv` | Buttons full width | ✅ |
| 13 | Audit Trail | `/audit` | `pages/Audit.tsx` | `/audit`, `/audit/verify` | Cards | ✅ |
| 14 | Administration | `/admin` | `pages/Admin.tsx` | `/admin/*` | Cards | 🟡 |
| 15 | About / Help | `/about` | `pages/About.tsx` | none (public) | — | ✅ |

## Shared components (`src/components/`)
| Component | Purpose |
|---|---|
| `AppShell` | Sidebar (lg+), drawer + bottom tab bar (mobile), DEMO banner, disclaimer |
| `ui/Button`, `ui/Badge`, `ui/Card`, `ui/Field` | Primitives with focus rings, 44px targets |
| `StatusBadge` | Status → colour + icon + text (never colour alone) |
| `DataTable` | Table on md+, card list below md |
| `PageHeader` | Title, description, actions |
| `EmptyState`, `ErrorState`, `Loading` | Async states |
