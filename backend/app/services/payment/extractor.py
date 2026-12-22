"""Passive payment element extractor (Module 8). Inspects publicly visible text only; never transacts."""
import re

from app.services.extraction.rules import extract

KEYWORD_METHODS: list[tuple[str, re.Pattern]] = [
    ("UPI_QR", re.compile(r"\b(?:scan\s+(?:this\s+)?qr|upi\s+qr|pay\s+via\s+qr)\b", re.I)),
    ("IMPS_NEFT_RTGS", re.compile(r"\b(?:imps|neft|rtgs|ifsc\s*[:\-]?\s*[A-Z]{4}0[A-Z0-9]{6})\b", re.I)),
    ("BANK_TRANSFER", re.compile(r"\b(?:account\s+number|a/c\s+no|bank\s+transfer|beneficiary\s+name)\b", re.I)),
    ("CARD", re.compile(r"\b(?:debit\s+card|credit\s+card|cvv|card\s+number)\b", re.I)),
    ("NET_BANKING", re.compile(r"\b(?:net\s*banking|internet\s+banking)\b", re.I)),
    ("PAYMENT_GATEWAY", re.compile(r"\b(?:razorpay|payu|cashfree|ccavenue|billdesk|stripe|paytm\s+gateway)\b", re.I)),
    ("GIFT_CARD", re.compile(r"\b(?:gift\s+card|amazon\s+voucher|google\s+play\s+card|itunes\s+card)\b", re.I)),
    ("CRYPTO", re.compile(r"\b(?:usdt|trc20|erc20|bitcoin|btc|ethereum|binance\s+pay)\b", re.I)),
]


def extract_payment_findings(text: str) -> list[dict]:
    if not text:
        return []
    findings: list[dict] = []
    seen: set[tuple[str, str | None]] = set()
    for h in extract(text):
        if h.type in ("UPI", "CRYPTO_WALLET"):
            method = "UPI" if h.type == "UPI" else "CRYPTO"
            key = (method, h.normalised)
            if key not in seen:
                seen.add(key)
                findings.append({"method": method, "value": h.normalised,
                                 "context": text[max(0, h.start - 40):min(len(text), h.end + 40)]})
    for method, pat in KEYWORD_METHODS:
        m = pat.search(text)
        if m:
            val = m.group(0)
            key = (method, val.lower())
            if key not in seen:
                seen.add(key)
                findings.append({"method": method, "value": val,
                                 "context": text[max(0, m.start() - 40):min(len(text), m.end() + 40)]})
    return findings
