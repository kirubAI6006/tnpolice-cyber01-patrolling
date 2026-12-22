import io, zipfile

from app.services.payment.extractor import extract_payment_findings
from app.workers.capture_worker import detect_block_code
from tests.conftest import token


def test_payment_auto_extractor():
    text = "Pay Rs 5000 via UPI scam.pay@ybl or scan this QR. Also accepts USDT TRC20 and Amazon voucher."
    methods = {f["method"] for f in extract_payment_findings(text)}
    assert {"UPI", "UPI_QR", "CRYPTO", "GIFT_CARD"} <= methods


def test_capture_block_detection():
    assert detect_block_code(401, "") == "LOGIN_REQUIRED"
    assert detect_block_code(403, "") == "ACCESS_DENIED"
    assert detect_block_code(200, "Please complete Cloudflare Turnstile to verify you are human") == "CAPTCHA_OR_BOT_PROTECTION"
    assert detect_block_code(200, "Normal public landing page") is None


def test_domain_enrich_offline_and_intel(client):
    o = token(client, "officer")
    dom = client.get("/api/v1/domains", headers=o).json()["items"][0]
    res = client.post(f"/api/v1/domains/{dom['id']}/enrich", headers=o)
    assert res.status_code == 200
    assert all(r["status"] == "NOT_QUERIED" for r in res.json())
    intel = client.get(f"/api/v1/domains/{dom['id']}/intelligence", headers=o).json()
    assert len(intel["records"]) >= 3 and "shared_infrastructure" in intel


def test_notice_docx_download(client):
    o, a, s = token(client, "officer"), token(client, "analyst"), token(client, "supervisor")
    ind = client.get("/api/v1/indicators?q=dailytask-earn", headers=o).json()["items"][0]
    rec = client.post("/api/v1/classifications", headers=o, json={"indicator_id": ind["id"]}).json()
    hv = client.post("/api/v1/verifications", headers=a, json={
        "recommendation_id": rec["id"], "action": "ACCEPT", "remarks": "Verified job task scam"
    }).json()
    n = client.post("/api/v1/notices", headers=s, json={"verification_id": hv["id"]}).json()
    r = client.get(f"/api/v1/notices/{n['id']}/download?format=docx", headers=s)
    assert r.status_code == 200 and r.content.startswith(b"PK")
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        xml = zf.read("word/document.xml").decode()
        assert "DRAFT" in xml and "REQUIRES LEGAL REVIEW" in xml


def test_xlsx_exports_and_rbac(client):
    a, s = token(client, "analyst"), token(client, "supervisor")
    r_ind = client.get("/api/v1/reports/indicators.xlsx", headers=a)
    assert r_ind.status_code == 200 and r_ind.content.startswith(b"PK")
    r_cmp = client.get("/api/v1/reports/complaints.xlsx", headers=a)
    assert r_cmp.status_code == 200 and r_cmp.content.startswith(b"PK")
    # analyst blocked from audit xlsx; supervisor allowed
    assert client.get("/api/v1/reports/audit.xlsx", headers=a).status_code == 403
    assert client.get("/api/v1/reports/audit.xlsx", headers=s).status_code == 200
