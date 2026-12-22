# Architecture

```mermaid
flowchart TB
  subgraph Client["Browser (desktop / tablet / phone)"]
    SPA["React SPA\nTanStack Query"]
  end
  subgraph Host["Single node (local-first)"]
    API["FastAPI /api/v1\nRBAC + audit"]
    SVC["Services: ingestion, extraction, correlation,\nscoring, classification, verification, reporting"]
    DB[("SQLite WAL\ncpdi.db")]
    FS[("Evidence FS\ndata/evidence")]
    SCH["APScheduler"]
    OLL["Ollama (optional)"]
  end
  subgraph Isolated["Isolated egress zone (off by default)"]
    CAP["Playwright capture worker"]
    ENR["Enrichment adapters"]
  end
  SPA -->|HTTPS JSON| API --> SVC --> DB
  SVC --> FS
  SVC -.optional.-> OLL
  SCH --> SVC
  SVC -.queue, SSRF-checked.-> CAP
  SVC -.flagged.-> ENR
```

## Request flow: import → verify
```mermaid
sequenceDiagram
  actor O as Officer
  participant W as Web
  participant A as API
  participant D as SQLite
  O->>W: upload NCRP.xlsx
  W->>A: POST /imports
  A->>A: SHA-256, validate, map, dedupe
  A->>D: batch + rows + complaints
  A->>A: L1 extraction w/ spans
  A->>D: indicators + occurrences + audit
  A-->>W: summary
  O->>W: open indicator, request classification
  W->>A: POST /classifications
  actor R as Analyst
  R->>W: verification queue
  W->>A: POST /verifications (action, remarks)
  A->>D: human_verifications + audit
```

## Offline behaviour
Core (import, extraction, correlation vs local DB, scoring, review, export) runs offline. Capture/enrichment return `NOT_RUN_OFFLINE` when `EXTERNAL_NETWORK_ENABLED=false`. Unavailable ≠ negative finding.
