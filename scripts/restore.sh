#!/usr/bin/env bash
set -euo pipefail
SRC_DIR="${1:?Usage: restore.sh <backup_dir>}"
DATA_DIR="${DATA_DIR:-./data}"

(cd "$SRC_DIR" && shasum -a 256 -c SHA256SUMS)
mkdir -p "$DATA_DIR/database"
if [ -f "$SRC_DIR/cpdi.db" ]; then
  cp "$SRC_DIR/cpdi.db" "$DATA_DIR/database/cpdi.db"
fi
if [ -f "$SRC_DIR/evidence.tar.gz" ]; then
  tar -xzf "$SRC_DIR/evidence.tar.gz" -C "$DATA_DIR"
fi
echo "Restore complete into $DATA_DIR"
