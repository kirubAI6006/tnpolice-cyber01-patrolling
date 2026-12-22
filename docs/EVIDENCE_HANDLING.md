# Evidence Handling

1. Uploaded file hashed (SHA-256) **before** parsing; stored read-only (`chmod 0444`) under `data/evidence/uploads/<uuid>.<ext>`.
2. Metadata (`evidence_files`): original filename, size, MIME, algorithm, hash, uploader, timestamp.
3. Screenshots + extracted text hashed separately (capture worker).
4. Generated reports/notices hashed on creation.
5. Every access/export/generation logged in `audit_events` (hash chained: `hash = sha256(prev_hash + canonical_json(event))`).
6. Evidence directory outside web root; served only via authorised API.

**Limitation:** SHA-256 proves a file is unchanged relative to the recorded hash. It does not prove truth or origin of content, and a hash alone does not establish legal admissibility.

Backup: see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).
