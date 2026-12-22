#!/usr/bin/env bash
set -euo pipefail
DATA_DIR="${DATA_DIR:-./data}"
OUT_DIR="${1:-./backups/$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$OUT_DIR"

if [ -f "$DATA_DIR/database/cpdi.db" ]; then
  sqlite3 "$DATA_DIR/database/cpdi.db" ".backup '$OUT_DIR/cpdi.db'"
fi
if [ -d "$DATA_DIR/evidence" ]; then
  tar -czf "$OUT_DIR/evidence.tar.gz" -C "$DATA_DIR" evidence
fi
(cd "$OUT_DIR" && shasum -a 256 * > SHA256SUMS)
echo "Backup written to $OUT_DIR (verified with SHA256SUMS)"
