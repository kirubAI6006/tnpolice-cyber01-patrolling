# Design System

Direction: **operational ledger**. Restrained government tool. Light neutral surfaces, black ink, police-yellow as the single operational accent. Red only for high/critical risk. Green only for verified/benign. No gradients, glows, emoji, or decorative motion.

## Tokens (`frontend/src/index.css` `@theme`)
| Token | Value | Use |
|---|---|---|
| `--color-ink` | `#111214` | Text, sidebar bg |
| `--color-ink-2` | `#3a3d42` | Secondary text |
| `--color-muted` | `#6b7078` | Meta text (AA on paper) |
| `--color-paper` | `#f5f5f3` | App background |
| `--color-surface` | `#ffffff` | Panels |
| `--color-line` | `#dedfdb` | Borders |
| `--color-signal` | `#f5c400` | Accent: active nav, primary button, focus ring |
| `--color-signal-ink` | `#1a1600` | Text on yellow |
| `--color-risk` | `#b42318` | High/critical, errors |
| `--color-warn` | `#b54708` | Medium, requires verification |
| `--color-ok` | `#067647` | Verified, benign |
| `--color-info` | `#175cd3` | Neutral info |

Typography: **IBM Plex Sans** (UI), **IBM Plex Mono** (hashes, indicator values, IDs). Scale 12/13/14/16/20/24/32. Numbers `tabular-nums`.
Spacing: 4px base (4, 8, 12, 16, 24, 32, 48). Radius: 6px controls, 8px panels. Shadows: none; borders define structure.

## Components
- **Button**: primary (yellow/black), secondary (white/line), danger (risk). Min 44px tall on touch, 36px on lg.
- **StatusBadge**: icon + label + tone. e.g. `BLACKLISTED_CONFIRMED` → risk tone + ShieldAlert icon.
- **Panel**: white, 1px line, 8px radius, header row with label.
- **DataTable**: dense rows on desktop; cards on mobile with label/value pairs.
- **Focus**: 2px signal ring + 2px offset, always visible on keyboard.

## Status → tone map
| Status | Tone |
|---|---|
| NEW, UNKNOWN, NOT_FOUND, PENDING | neutral |
| PREVIOUSLY_REPORTED, SUSPECTED, REPORTED, MEDIUM, REQUIRES_VERIFICATION, POSSIBLE | warn |
| BLACKLISTED_CONFIRMED, HIGH, CRITICAL, OBSERVED (red flag) | risk |
| WHITELISTED, LOW, CONFIRMED (benign), BENIGN_FALSE_POSITIVE | ok |
| UNDER_MONITORING, NOT_ASSESSED, NOT_RUN_OFFLINE | info |

## Responsive
Mobile-first CSS, desktop-first information density. See [stack/FRONTEND.md](stack/FRONTEND.md).
