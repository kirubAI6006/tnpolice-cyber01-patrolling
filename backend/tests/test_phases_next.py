from pathlib import Path
import json

from app.services.extraction.context import extract_context
from app.services.extraction.evaluate import evaluate_file
from app.services.extraction.llm import validate_proposals
from tests.conftest import token


def test_l2_context_nlp_english_and_tamil():
    hits = extract_context("He contacted me on Telegram and said indha link click pannen for processing fee.")
    labels = {h.label for h in hits}
    assert {"TELEGRAM_CONTEXT", "WEBSITE_CONTEXT", "PAYMENT_CONTEXT"} <= labels


def test_l3_llm_rejects_hallucinated_spans():
    text = "Paid to fraud.pay@ybl via fake-bank.in"
    payload = json.dumps([
        {"type": "UPI", "value": "fraud.pay@ybl", "start": 8, "end": 21, "evidence_text": "fraud.pay@ybl", "confidence": 0.9},
        {"type": "DOMAIN", "value": "invented.com", "start": 0, "end": 12, "evidence_text": "invented.com", "confidence": 0.9},
    ])
    hits = validate_proposals(text, payload, "llama3.1:8b")
    assert len(hits) == 1 and hits[0].normalised == "fraud.pay@ybl" and hits[0].confidence <= 0.8


def test_gold_evaluation_metrics():
    gold = Path(__file__).resolve().parent / "gold" / "extraction_gold.jsonl"
    res = evaluate_file(gold)
    assert res["samples"] == 20
    assert res["overall"]["f1"] == 1.0
    assert res["negative_fpr"] == 0.0


def test_notice_draft_requires_verified_and_generates_pdf(client):
    o, a, s = token(client, "officer"), token(client, "analyst"), token(client, "supervisor")
    ind = client.get("/api/v1/indicators?q=tnebillpay", headers=o).json()["items"][0]
    rec = client.post("/api/v1/classifications", headers=o, json={"indicator_id": ind["id"]}).json()
    hv_rej = client.post("/api/v1/verifications", headers=a, json={
        "recommendation_id": rec["id"], "action": "REJECT", "remarks": "Insufficient evidence"
    }).json()
    # rejected verification must be blocked from notice generation
    assert client.post("/api/v1/notices", headers=s, json={"verification_id": hv_rej["id"]}).status_code == 400

    # confirmed verification generates watermarked PDF
    ind2 = client.get("/api/v1/indicators?q=stockpro-trading", headers=o).json()["items"][0]
    rec2 = client.post("/api/v1/classifications", headers=o, json={"indicator_id": ind2["id"]}).json()
    hv_ok = client.post("/api/v1/verifications", headers=a, json={
        "recommendation_id": rec2["id"], "action": "ACCEPT", "remarks": "Verified investment fraud"
    }).json()
    n = client.post("/api/v1/notices", headers=s, json={"verification_id": hv_ok["id"]})
    assert n.status_code == 200 and n.json()["status"] == "DRAFT_FOR_LEGAL_REVIEW"
    dl = client.get(f"/api/v1/notices/{n.json()['id']}/download", headers=s)
    assert dl.status_code == 200 and dl.content.startswith(b"%PDF")


def test_monitoring_offline_and_diff_alert(client):
    a = token(client, "analyst")
    dom = client.get("/api/v1/domains", headers=a).json()["items"][0]
    t = client.post("/api/v1/monitoring/targets", headers=a, json={"domain_id": dom["id"]}).json()
    # offline run returns NOT_RUN_OFFLINE
    r0 = client.post(f"/api/v1/monitoring/targets/{t['id']}/run", headers=a, json={}).json()
    assert r0["status"] == "NOT_RUN_OFFLINE"
    # two snapshots trigger diff + HIGH alert on payment_id change
    r1 = client.post(f"/api/v1/monitoring/targets/{t['id']}/run", headers=a,
                     json={"snapshot": {"ip": "1.2.3.4", "payment_id": "a@ybl"}}).json()
    assert r1["status"] == "COMPLETED" and r1["changes"] == []
    r2 = client.post(f"/api/v1/monitoring/targets/{t['id']}/run", headers=a,
                     json={"snapshot": {"ip": "5.6.7.8", "payment_id": "b@ybl"}}).json()
    assert {c["field"] for c in r2["changes"]} == {"ip", "payment_id"}
    al = client.get("/api/v1/alerts", headers=a).json()
    assert al and al[0]["severity"] == "HIGH"
    assert client.post(f"/api/v1/alerts/{al[0]['id']}/ack", headers=a).status_code == 200
