"""NCRP CSV/XLSX import: hash first, never modify source, configurable mapping, dedupe w/o discard."""
from dataclasses import dataclass, field
import csv, hashlib, io, json, os, re, uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AppError
from app.models import Complaint, ComplaintSourceRow, EvidenceFile, ImportBatch, User
from app.services import audit
from app.services.correlation.matcher import correlate
from app.services.extraction.pipeline import run_for_complaint

# canonical field -> accepted header aliases (lowercased, non-alnum stripped). Configurable; not invented NCRP fields.
DEFAULT_MAPPING: dict[str, list[str]] = {
    "ncrp_ack_no": ["acknowledgementno", "ackno", "acknowledgementnumber", "complaintid", "ncrpackno"],
    "complaint_date": ["complaintdate", "date", "incidentdate", "reporteddate"],
    "category": ["category", "crimecategory", "subcategory"],
    "district": ["district", "policestation", "ps"],
    "narrative": ["crimeadditionalinformation", "additionalinformation", "narrative", "description", "complaintdescription"],
    "suspect_details": ["suspectdetails", "suspectinformation", "suspect", "suspectmobile", "suspecturl"],
}
ALLOWED = {".csv", ".xlsx"}


def _key(h: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (h or "").lower())


def resolve_mapping(headers: list[str], override: dict[str, str] | None = None) -> dict[str, str]:
    keys = {_key(h): h for h in headers}
    out: dict[str, str] = {}
    for canon, aliases in DEFAULT_MAPPING.items():
        if override and override.get(canon) in headers:
            out[canon] = override[canon]
            continue
        for a in aliases:
            if a in keys:
                out[canon] = keys[a]
                break
    return out


def _rows(ext: str, data: bytes) -> tuple[list[str], list[list[str]]]:
    if ext == ".csv":
        text = data.decode("utf-8-sig", errors="replace")
        r = list(csv.reader(io.StringIO(text)))
    else:
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)  # no macros, cached values only
        ws = wb.worksheets[0]
        r = [["" if v is None else str(v) for v in row] for row in ws.iter_rows(values_only=True)]
        wb.close()
    if not r:
        raise AppError(400, "EMPTY_FILE", "File has no rows")
    return [h.strip() for h in r[0]], r[1:]


@dataclass
class Summary:
    batch_id: str
    rows_read: int = 0
    accepted: int = 0
    duplicate: int = 0
    rejected: int = 0
    indicators: int = 0
    warnings: list[str] = field(default_factory=list)


def import_file(db: Session, user: User, filename: str, data: bytes, mapping_override: dict | None = None) -> Summary:
    s = get_settings()
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED:
        raise AppError(400, "UNSUPPORTED_FILE", "Only .csv and .xlsx accepted (no macro-enabled files)")
    if len(data) > s.max_upload_mb * 1024 * 1024:
        raise AppError(413, "FILE_TOO_LARGE", f"Max {s.max_upload_mb} MB")
    if ext == ".xlsx" and not data.startswith(b"PK"):
        raise AppError(400, "INVALID_CONTENT", "File content is not a valid XLSX")

    sha = hashlib.sha256(data).hexdigest()
    store = s.data_dir / "evidence" / "uploads"
    store.mkdir(parents=True, exist_ok=True)
    path = store / f"{uuid.uuid4()}{ext}"  # never trust client filename for path
    path.write_bytes(data)
    os.chmod(path, 0o444)
    safe_name = Path(filename).name[:255] or "upload"
    ev = EvidenceFile(kind="upload", original_name=safe_name, stored_path=str(path),
                      size_bytes=len(data), mime="text/csv" if ext == ".csv" else
                      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                      sha256=sha, created_by=user.id)
    db.add(ev)
    db.flush()

    headers, rows = _rows(ext, data)
    if len(rows) > s.max_rows:
        raise AppError(413, "TOO_MANY_ROWS", f"Max {s.max_rows} rows")
    mapping = resolve_mapping(headers, mapping_override)
    reimport = db.execute(select(ImportBatch).where(ImportBatch.sha256 == sha)).first() is not None
    b = ImportBatch(filename=safe_name, sha256=sha, evidence_file_id=ev.id, uploaded_by=user.id,
                    is_reimport=reimport, column_mapping=mapping, is_demo=s.is_demo)
    db.add(b)
    db.flush()
    sm = Summary(batch_id=b.id)
    if reimport:
        sm.warnings.append("Same file hash imported before; rows flagged as duplicates where fingerprints match")
    if "narrative" not in mapping:
        sm.warnings.append("No narrative column detected; set column mapping")
    seen: set[str] = set()
    touched_ids: set[str] = set()

    for i, row in enumerate(rows, start=2):
        sm.rows_read += 1
        raw = {h: (row[j] if j < len(row) else "") for j, h in enumerate(headers)}
        fp = hashlib.sha256(json.dumps(raw, sort_keys=True).encode()).hexdigest()
        vals = {c: (raw.get(h) or "").strip() for c, h in mapping.items()}
        status, reason = "ACCEPTED", None
        if not any(v.strip() for v in raw.values()):
            status, reason = "REJECTED", "Empty row"
        elif not vals.get("narrative") and not vals.get("suspect_details"):
            status, reason = "REJECTED", "Missing narrative and suspect details"
        elif fp in seen or db.execute(select(ComplaintSourceRow.id).where(
                ComplaintSourceRow.fingerprint == fp, ComplaintSourceRow.status == "ACCEPTED")).first():
            status, reason = "DUPLICATE", "Identical row already imported"
        seen.add(fp)
        sr = ComplaintSourceRow(batch_id=b.id, row_number=i, raw=raw, fingerprint=fp, status=status, reason=reason)
        db.add(sr)
        db.flush()
        if status == "ACCEPTED":
            c = Complaint(batch_id=b.id, source_row_id=sr.id, **{k: v[:10000] for k, v in vals.items()})
            db.add(c)
            db.flush()
            hits, ids = run_for_complaint(db, c)
            sm.indicators += hits
            touched_ids.update(ids)
            sm.accepted += 1
        elif status == "DUPLICATE":
            sm.duplicate += 1
        else:
            sm.rejected += 1

    # Auto-correlate all newly extracted indicators against local intel (eliminates manual per-row clicking)
    from app.models import Indicator
    for ind_id in touched_ids:
        ind = db.get(Indicator, ind_id)
        if ind:
            correlate(db, ind)

    b.rows_read, b.rows_accepted, b.rows_duplicate, b.rows_rejected = sm.rows_read, sm.accepted, sm.duplicate, sm.rejected
    b.warnings = sm.warnings
    audit.record(db, user, "IMPORT_UPLOADED", "import_batch", b.id,
                 {"sha256": sha, "rows": sm.rows_read, "accepted": sm.accepted, "rejected": sm.rejected})
    db.commit()
    return sm
