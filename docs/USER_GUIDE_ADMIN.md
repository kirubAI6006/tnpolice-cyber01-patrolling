# Administrator Guide

- **Users & roles**: Administration → Users. Roles: OFFICER, ANALYST, SUPERVISOR, ADMIN.
- **Scoring rules**: edit `backend/scoring_rules/*.yaml`, bump `version`; engine records ruleset SHA-256 with each assessment. UI editor pending.
- **Network features**: `EXTERNAL_NETWORK_ENABLED=true` only after policy approval; configure egress allowlist at firewall.
- **LLM**: set `OLLAMA_URL`, register model in `model_registry`.
- **Audit**: Audit Trail → *Verify chain*. Any break = tampering or corruption; escalate.
- **Backup/restore**: see DEPLOYMENT_GUIDE / DEVOPS.
- **Retention**: `application_settings.retention_days` (enforcement job pending).
