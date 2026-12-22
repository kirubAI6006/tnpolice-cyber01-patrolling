# Frontend Stack

## Principles
- Desktop-first operational UI, fully usable on tablet and phone (field officers).
- Server state in TanStack Query; no Redux. Auth token in Context + `sessionStorage`.
- Backend enforces RBAC; UI hides actions only for clarity.
- Never render captured HTML. Text only, escaped by React.

## Responsive strategy
| Breakpoint | Layout |
|---|---|
| < 768px (mobile) | Top bar + slide-in drawer nav + bottom tab bar (Overview, Imports, Indicators, Verify, More). Tables render as stacked cards. |
| 768–1023px (tablet) | Drawer nav, 2-col grids, tables scroll horizontally inside container. |
| ≥ 1024px (desktop) | Fixed 264px sidebar, 4-col metric grid, full tables. |

Tap targets ≥ 44px. `min-h-[100dvh]`. Safe-area padding for bottom bar (`env(safe-area-inset-bottom)`).

## Key libs
`react`, `react-dom`, `react-router`, `@tanstack/react-query`, `lucide-react`, `tailwindcss`, `@tailwindcss/vite`, `vitest`, `@testing-library/react`.

## Data layer
`src/services/api.ts` — fetch wrapper: base `/api/v1` (proxied by Vite to :8000), bearer token, typed errors `{error:{code,message}}`.
`src/hooks/useApi.ts` — query hooks per resource.

## Env
`VITE_API_BASE` (default `/api/v1`).
