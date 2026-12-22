import io, os, subprocess, tempfile, zipfile
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app.services.classification.rules import recommend
from app.services.scoring.engine import assess
from app.services.scoring.evaluator import eval_expr
from tests.conftest import token


def test_declarative_evaluator_all_operators():
    ctx = {"beneficiary": "personal", "modes": ["crypto"], "alt": False}
    assert eval_expr({"eq": ["beneficiary", "personal"]}, ctx)
    assert not eval_expr({"eq": ["beneficiary", "business"]}, ctx)
    assert eval_expr({"in": ["modes", ["crypto", "gift"]]}, ctx)
    assert eval_expr({"and": [{"eq": ["beneficiary", "personal"]}, {"not": {"eq": ["alt", True]}}]}, ctx)
    assert eval_expr({"or": [{"eq": ["beneficiary", "business"]}, {"eq": ["alt", False]}]}, ctx)
    assert not eval_expr({"not": {"eq": ["alt", False]}}, ctx)


def test_score_recomputation_exact(client):
    a = token(client, "analyst")
    obs = {
        "PAY-01": {"status": "OBSERVED", "confidence": "HIGH"},
        "PAY-02": {"status": "POSSIBLE", "confidence": "MEDIUM"},
        "PAY-11": {"status": "OBSERVED", "confidence": "HIGH"},
    }
    stored = client.post("/api/v1/risk/assess", headers=a, json={
        "target_type": "DOMAIN", "target_ref": "recompute.xyz", "score_type": "PAYMENT", "observations": obs
    }).json()
    recomputed = assess("PAYMENT", {f["rule_code"]: {"status": f["status"]} for f in stored["flags"]})
    assert recomputed["percentage"] == stored["percentage"]
    assert recomputed["level"] == stored["level"]
    assert recomputed["weighted_score"] == stored["weighted_score"]
    assert recomputed["ruleset_sha256"] == stored["ruleset_sha256"]


def test_security_headers_csp(client):
    r = client.get("/api/v1/health")
    assert "frame-ancestors 'none'" in r.headers.get("content-security-policy", "")
    assert r.headers.get("x-content-type-options") == "nosniff"


def test_cookie_auth_and_csrf_enforced():
    from app.main import app
    with TestClient(app) as c:
        r = c.post("/api/v1/auth/login", json={"email": "analyst@demo.local", "password": "ChangeMe-Demo-2026"})
        assert r.status_code == 200
        assert "cpdi_session" in r.cookies and "cpdi_csrf" in r.cookies
        # GET via cookie succeeds without CSRF
        assert c.get("/api/v1/auth/me").status_code == 200
        # POST via cookie without X-CSRF-Token fails 403
        bad = c.post("/api/v1/captures", json={"url": "https://example.com"})
        assert bad.status_code == 403 and bad.json()["error"]["code"] == "CSRF_FAILED"
        # POST via cookie with matching X-CSRF-Token succeeds
        ok = c.post("/api/v1/captures", json={"url": "https://example.com"},
                    headers={"X-CSRF-Token": r.cookies["cpdi_csrf"]})
        assert ok.status_code == 200


def test_notice_demo_watermark_hashes_and_versioning(client):
    o, a, s = token(client, "officer"), token(client, "analyst"), token(client, "supervisor")
    ind = client.get("/api/v1/indicators?q=sbi-kyc", headers=o).json()["items"][0]
    rec = client.post("/api/v1/classifications", headers=o, json={"indicator_id": ind["id"]}).json()
    hv = client.post("/api/v1/verifications", headers=a, json={
        "recommendation_id": rec["id"], "action": "ACCEPT", "remarks": "Confirmed phishing"
    }).json()
    n1 = client.post("/api/v1/notices", headers=s, json={"verification_id": hv["id"]}).json()
    n2 = client.post("/api/v1/notices", headers=s, json={"verification_id": hv["id"]}).json()
    assert n1["version"] == 1 and n2["version"] == 2
    assert n1["pdf_sha256"] and n1["docx_sha256"]
    dl = client.get(f"/api/v1/notices/{n2['id']}/download?format=docx", headers=s)
    with zipfile.ZipFile(io.BytesIO(dl.content)) as zf:
        xml = zf.read("word/document.xml").decode()
        assert "DEMO" in xml and "NOT FOR OFFICIAL USE" in xml and "v2" in xml


def test_classification_l2_similarity():
    res = recommend(["Paid processing fee for instant loan credit"], "SUSPECTED", "DOMAIN",
                    reviewed_examples=[("instant loan credit processing fee scam", "FAKE_LOAN")])
    assert res["category"] == "FAKE_LOAN"
    assert res["features"]["similar_reviewed"]


@pytest.mark.parametrize("role,path,expected", [
    ("officer", "/api/v1/admin/users", 403),
    ("analyst", "/api/v1/admin/users", 403),
    ("supervisor", "/api/v1/admin/users", 403),
    ("admin", "/api/v1/admin/users", 200),
    ("officer", "/api/v1/audit", 403),
    ("analyst", "/api/v1/audit", 403),
    ("supervisor", "/api/v1/audit", 200),
    ("officer", "/api/v1/verifications/queue", 403),
    ("analyst", "/api/v1/verifications/queue", 200),
])
def test_rbac_matrix(client, role, path, expected):
    assert client.get(path, headers=token(client, role)).status_code == expected


def test_backup_and_restore_scripts():
    root = Path(__file__).resolve().parents[2]
    tmp_data = Path(tempfile.mkdtemp(prefix="cpdi-bk-data-"))
    tmp_out = Path(tempfile.mkdtemp(prefix="cpdi-bk-out-"))
    tmp_rest = Path(tempfile.mkdtemp(prefix="cpdi-bk-rest-"))
    (tmp_data / "database").mkdir()
    (tmp_data / "evidence").mkdir()
    (tmp_data / "evidence" / "sample.txt").write_text("evidence-integrity-check")
    env = {**os.environ, "DATA_DIR": str(tmp_data)}
    subprocess.run(["bash", str(root / "scripts/backup.sh"), str(tmp_out)], env=env, check=True)
    assert (tmp_out / "SHA256SUMS").exists()
    env_r = {**os.environ, "DATA_DIR": str(tmp_rest)}
    subprocess.run(["bash", str(root / "scripts/restore.sh"), str(tmp_out)], env=env_r, check=True)
    assert (tmp_rest / "evidence" / "sample.txt").read_text() == "evidence-integrity-check"


def test_agentic_triage_and_protected_portal_lookalike(client):
    o = token(client, "officer")
    # tnebillpay-update.in looks like protected portal / blacklisted domain
    ind = client.get("/api/v1/indicators?q=tnebillpay", headers=o).json()["items"][0]
    r = client.post(f"/api/v1/indicators/{ind['id']}/triage", headers=o)
    assert r.status_code == 200
    body = r.json()
    assert body["recommendation_id"] and body["matches"] >= 1


def test_admin_intel_and_rule_weight_configurator(client):
    o, ad = token(client, "officer"), token(client, "admin")
    # officer blocked from updating scoring rules
    assert client.put("/api/v1/admin/scoring-rules/PAYMENT", headers=o,
                      json={"version": "payment-1.0.9", "weights": {"PAY-01": 9}}).status_code == 403
    # admin adds local intel record
    ir = client.post("/api/v1/admin/intel-records", headers=ad,
                     json={"type": "DOMAIN", "value": "tnpolice-fake-alert.in", "status": "BLACKLISTED_CONFIRMED"})
    assert ir.status_code == 200 and ir.json()["value"] == "tnpolice-fake-alert.in"
    # admin updates rule weight & restores original cleanly
    orig = client.get("/api/v1/risk/rules?score_type=PAYMENT", headers=ad).json()
    orig_w = next(r["weight"] for r in orig["rules"] if r["code"] == "PAY-01")
    try:
        up = client.put("/api/v1/admin/scoring-rules/PAYMENT", headers=ad,
                        json={"version": "payment-1.0.1-test", "weights": {"PAY-01": 9.5}})
        assert up.status_code == 200 and up.json()["version"] == "payment-1.0.1-test"
    finally:
        client.put("/api/v1/admin/scoring-rules/PAYMENT", headers=ad,
                   json={"version": orig["version"], "weights": {"PAY-01": orig_w}})

