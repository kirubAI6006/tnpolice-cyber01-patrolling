import csv, io
from collections.abc import Iterable

from openpyxl import Workbook

DANGEROUS = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(v) -> str:
    s = "" if v is None else str(v)
    return "'" + s if s.startswith(DANGEROUS) else s


def to_csv(header: list[str], rows: Iterable[list], meta: list[str]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    for m in meta:
        w.writerow([safe_cell(m)])
    w.writerow(header)
    for r in rows:
        w.writerow([safe_cell(c) for c in r])
    return buf.getvalue()


def to_xlsx(sheet_name: str, header: list[str], rows: Iterable[list], meta: list[str]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name[:31]
    for m in meta:
        ws.append([safe_cell(m)])
    ws.append(header)
    for r in rows:
        ws.append([safe_cell(c) for c in r])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
