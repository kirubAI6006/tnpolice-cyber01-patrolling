"""Hybrid classification recommendation (Section 6):
1. Deterministic rules & keyword features
2. Similarity to previously human-reviewed examples (supporting evidence only)
3. Optional local Ollama advisory narrative (cannot override rules or finalise)
"""
from difflib import SequenceMatcher
import json
import urllib.request

from app.core.config import get_settings

MODEL = ("hybrid-classifier", "1.1")

CATEGORIES = [
    "PHISHING", "FAKE_WEBSITE", "IMPERSONATION", "FAKE_GOVERNMENT", "FAKE_BANKING", "FAKE_INVESTMENT",
    "FAKE_LOAN", "FAKE_JOB", "FAKE_ECOMMERCE", "FAKE_CUSTOMER_CARE", "FAKE_SERVICE_PROVIDER",
    "FAKE_SOCIAL_LOGIN", "MALWARE", "SCAM_LANDING", "GAMBLING", "ILLEGAL_CONTENT", "FRAUDULENT_PAYMENT",
    "CRYPTO_SCAM", "OTHER_CYBER_FRAUD", "SUSPICIOUS_UNDETERMINED", "BENIGN",
]

KEYWORDS = {
    "FAKE_INVESTMENT": ["invest", "trading", "returns", "profit", "stock", "ipo", "double"],
    "FAKE_LOAN": ["loan", "emi", "instant credit"],
    "FAKE_JOB": ["job", "task", "part time", "part-time", "work from home", "recruit", "like and earn"],
    "FAKE_CUSTOMER_CARE": ["customer care", "helpline", "support number", "refund"],
    "FAKE_BANKING": ["kyc", "bank", "account blocked", "pan update"],
    "FAKE_ECOMMERCE": ["order", "delivery", "shopping", "cash on delivery", "discount"],
    "CRYPTO_SCAM": ["usdt", "bitcoin", "crypto", "wallet"],
    "GAMBLING": ["betting", "casino", "rummy", "satta"],
    "FAKE_GOVERNMENT": ["gov", "electricity bill", "traffic challan", "aadhaar"],
    "PHISHING": ["otp", "password", "login", "verify your"],
}


def _similarity_support(target_text: str, reviewed_examples: list[tuple[str, str]]) -> list[dict]:
    """Compare against human-reviewed (target_ref_or_text, final_category) examples. Supporting only."""
    out: list[dict] = []
    t = target_text.lower()[:500]
    for ex_text, ex_cat in reviewed_examples:
        sim = round(SequenceMatcher(None, t, ex_text.lower()[:500]).ratio(), 2)
        if sim >= 0.45:
            out.append({"example_category": ex_cat, "similarity": sim})
    out.sort(key=lambda x: x["similarity"], reverse=True)
    return out[:3]


def _llm_advisory(text: str, rule_category: str) -> str | None:
    url = get_settings().ollama_url
    if not url or not text:
        return None
    prompt = f"Rule engine suggested {rule_category}. Give a 1-sentence factual note on what needs human verification:\n{text[:1200]}"
    req = urllib.request.Request(
        f"{url.rstrip('/')}/api/generate",
        data=json.dumps({"model": "llama3.1:8b", "prompt": prompt, "stream": False}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return (json.loads(resp.read().decode()).get("response") or "").strip()[:300] or None
    except Exception:
        return None


def recommend(narratives: list[str], intel_status: str, indicator_type: str,
              reviewed_examples: list[tuple[str, str]] | None = None) -> dict:
    text = " ".join(narratives).lower()
    scores = {c: sum(text.count(k) for k in ks) for c, ks in KEYWORDS.items()}
    best, hits = max(scores.items(), key=lambda x: x[1]) if scores else ("SUSPICIOUS_UNDETERMINED", 0)
    sim_matches = _similarity_support(text, reviewed_examples or [])
    features = {
        "keyword_hits": {k: v for k, v in scores.items() if v},
        "intel_status": intel_status,
        "indicator_type": indicator_type,
        "complaint_count": len(narratives),
        "similar_reviewed": sim_matches,
    }
    contradictory, missing = [], ["Website capture not available", "Domain enrichment not run"]
    if intel_status == "WHITELISTED":
        contradictory.append("Indicator is on a configured whitelist")
    if hits == 0:
        cat, conf = "SUSPICIOUS_UNDETERMINED", 0.3
    else:
        cat = best
        conf = min(0.9, 0.4 + 0.1 * hits + (0.15 if intel_status == "BLACKLISTED_CONFIRMED" else 0)
                   + (0.05 if len(narratives) > 1 else 0) - (0.3 if contradictory else 0))
    expl = (f"Keyword features favour {cat} ({hits} hits) across {len(narratives)} complaint(s); "
            f"intelligence status {intel_status}. Recommendation only — requires human verification.")
    if sim_matches:
        expl += f" Supporting similarity to reviewed example ({sim_matches[0]['example_category']}, {sim_matches[0]['similarity']})."
    adv = _llm_advisory(text, cat)
    if adv:
        expl += f" Advisory note: {adv}"
    return {"category": cat, "confidence": round(max(conf, 0.05), 2), "features": features,
            "explanation": expl, "contradictory": contradictory, "missing": missing}
