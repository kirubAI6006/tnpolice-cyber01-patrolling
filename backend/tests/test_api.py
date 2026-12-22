from tests.conftest import token


def test_login_bad(client):
    r = client.post("/api/v1/auth/login", json={"email": "officer@demo.local", "password": "nope"})
    assert r.status_code == 401 and r.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_unauth(client):
    assert client.get("/api/v1/indicators").status_code == 401


def test_rbac_officer_cannot_admin(client):
    assert client.get("/api/v1/admin/users", headers=token(client, "officer")).status_code == 403


def test_seed_import_and_dashboard(client):
    h = token(client, "officer")
    m = client.get("/api/v1/dashboard/metrics", headers=h).json()
    assert m["complaints"] == 6 and m["indicators"] > 5 and m["is_demo"]
    b = client.get("/api/v1/imports", headers=h).json()["items"][0]
    assert (b["rows_accepted"], b["rows_duplicate"], b["rows_rejected"]) == (6, 1, 1)
    d = client.get(f"/api/v1/imports/{b['id']}", headers=h).json()
    assert {i["reason"] for i in d["issues"]} == {"Identical row already imported", "Missing narrative and suspect details"}


def test_upload_rejects_bad_ext(client):
    r = client.post("/api/v1/imports", headers=token(client, "officer"), files={"file": ("x.xlsm", b"PK", "application/octet-stream")})
    assert r.status_code == 400


def test_correlate_classify_verify_flow(client):
    o, a = token(client, "officer"), token(client, "analyst")
    items = client.get("/api/v1/indicators?q=quick-loan", headers=o).json()["items"]
    ind = next(i for i in items if i["type"] == "DOMAIN")
    ms = client.post(f"/api/v1/indicators/{ind['id']}/correlate", headers=o).json()
    assert ms[0]["match_type"] == "EXACT"
    assert client.get(f"/api/v1/indicators/{ind['id']}", headers=o).json()["intel_status"] == "BLACKLISTED_CONFIRMED"
    rec = client.post("/api/v1/classifications", headers=o, json={"indicator_id": ind["id"]}).json()
    assert rec["review_state"] == "PENDING_REVIEW" and rec["category"] == "FAKE_LOAN"
    # officer cannot verify
    body = {"recommendation_id": rec["id"], "action": "ACCEPT", "remarks": "Matches complaint evidence"}
    assert client.post("/api/v1/verifications", headers=o, json=body).status_code == 403
    assert client.post("/api/v1/verifications", headers=a, json=body).status_code == 200
    assert client.post("/api/v1/verifications", headers=a, json=body).status_code == 409


def test_typo_match(client):
    o = token(client, "officer")
    ind = client.get("/api/v1/indicators?q=sbi-kyc-verfy", headers=o).json()["items"][0]
    ms = client.post(f"/api/v1/indicators/{ind['id']}/correlate", headers=o).json()
    assert ms and ms[0]["match_type"] == "TYPO_SIMILARITY"


def test_capture_offline_and_ssrf(client):
    o = token(client, "officer")
    assert client.post("/api/v1/captures", headers=o, json={"url": "http://169.254.169.254/"}).status_code == 400
    r = client.post("/api/v1/captures", headers=o, json={"url": "https://example.com"}).json()
    assert r["failure_code"] == "NOT_RUN_OFFLINE"


def test_export_and_audit_chain(client):
    s = token(client, "supervisor")
    r = client.get("/api/v1/reports/indicators.csv", headers=s)
    assert r.status_code == 200 and "Intelligence support only" in r.text
    v = client.get("/api/v1/audit/verify", headers=s).json()
    assert v["valid"] and v["checked"] > 5
