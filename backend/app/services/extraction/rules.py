"""Layer 1 deterministic extraction. Every hit keeps raw value + offsets into source text."""
from dataclasses import dataclass
import re

EXTRACTOR = ("rules-extractor", "1.0")


@dataclass
class Hit:
    type: str
    raw: str
    normalised: str
    start: int
    end: int
    confidence: float


TLDS = r"(?:com|in|net|org|info|xyz|top|online|site|shop|club|live|app|io|co|me|biz|vip|cc|tk|ml|ga|gov\.in|co\.in|org\.in|net\.in)"
DOT = r"(?:\.|\[\.\]|\(\.\)|\[dot\]|\(dot\)|\s?dot\s?)"

PATTERNS: list[tuple[str, re.Pattern, float]] = [
    ("TELEGRAM", re.compile(r"(?:https?://)?(?:t\.me|telegram\.me)/[A-Za-z0-9_+]{3,64}", re.I), 0.98),
    ("WHATSAPP", re.compile(r"(?:https?://)?(?:wa\.me/\+?\d{8,15}|chat\.whatsapp\.com/[A-Za-z0-9]{10,40}|api\.whatsapp\.com/send\?phone=\d{8,15})", re.I), 0.98),
    ("INSTAGRAM", re.compile(r"(?:https?://)?(?:www\.)?instagram\.com/[A-Za-z0-9_.]{2,30}", re.I), 0.97),
    ("FACEBOOK", re.compile(r"(?:https?://)?(?:www\.|m\.)?(?:facebook|fb)\.com/[A-Za-z0-9_.\-/?=]{2,80}", re.I), 0.97),
    ("URL", re.compile(rf"(?:h(?:tt|xx)ps?|ftp)(?::|\[:\])//[^\s<>\"'()]+", re.I), 0.97),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), 0.97),
    ("UPI", re.compile(r"\b[A-Za-z0-9.\-_]{2,64}@(?:ok(?:axis|hdfcbank|icici|sbi)|ybl|ibl|axl|paytm|upi|apl|ptyes|ptaxis|pthdfc|ptsbi|kotak|icici|hdfcbank|sbi|axisbank|barodampay|idfcbank|federal|rbl|aubank|yesbank|freecharge|jupiteraxis|slc|fbl|airtel|jio)\b", re.I), 0.95),
    ("DOMAIN", re.compile(rf"\b(?:[a-z0-9](?:[a-z0-9\-]{{0,61}}[a-z0-9])?{DOT})+{TLDS}\b", re.I), 0.85),
    ("PHONE", re.compile(r"(?<![\w@])(?:\+?91[\s\-]?|0)?[6-9]\d{4}[\s\-]?\d{5}(?!\d)|(?<![\w@])\+(?!91)\d{1,3}(?:[\s\-]?\d{2,5}){2,4}(?!\d)"), 0.9),
    ("CRYPTO_WALLET", re.compile(r"\b(?:bc1[a-z0-9]{25,39}|[13][a-km-zA-HJ-NP-Z1-9]{25,34}|0x[a-fA-F0-9]{40}|T[1-9A-HJ-NP-Za-km-z]{33})\b"), 0.8),
    ("TELEGRAM_HANDLE", re.compile(r"(?i)(?:telegram|tg)\s*(?:id|handle|username)?\s*[:\-]?\s*(@[A-Za-z0-9_]{5,32})"), 0.8),
]


def _undefang(s: str) -> str:
    s = re.sub(r"^hxxp", "http", s, flags=re.I)
    s = s.replace("[:]", ":")
    return re.sub(r"\[\.\]|\(\.\)|\[dot\]|\(dot\)|\s?dot\s?", ".", s, flags=re.I)


def normalise(t: str, raw: str) -> str:
    v = raw.strip().rstrip(".,;:)!")
    if t in ("URL", "DOMAIN", "TELEGRAM", "WHATSAPP", "INSTAGRAM", "FACEBOOK"):
        v = _undefang(v).lower()
        if t == "DOMAIN":
            v = v.removeprefix("www.")
        else:
            v = re.sub(r"^https?://", "", v).removeprefix("www.").rstrip("/")
    elif t in ("EMAIL", "UPI", "TELEGRAM_HANDLE"):
        v = v.lower()
    elif t == "PHONE":
        d = re.sub(r"\D", "", v)
        if raw.strip().startswith("+") and not d.startswith("91"):
            v = "+" + d
        else:
            d = d[-10:]
            v = "+91" + d
    return v


def extract(text: str) -> list[Hit]:
    if not text:
        return []
    hits: list[Hit] = []
    taken: list[tuple[int, int]] = []
    for t, pat, conf in PATTERNS:
        for m in pat.finditer(text):
            s, e = (m.start(1), m.end(1)) if m.groups() else (m.start(), m.end())
            raw = text[s:e]
            raw_clean = raw.rstrip(".,;:)!")
            e = s + len(raw_clean)
            if any(s < te and e > ts for ts, te in taken):
                continue  # covered by more specific pattern
            if t == "DOMAIN" and "@" in text[max(0, s - 1):s]:
                continue
            taken.append((s, e))
            hits.append(Hit(t, raw_clean, normalise(t, raw_clean), s, e,
                            conf * (0.85 if t == "DOMAIN" and "[" not in raw_clean and "." not in raw_clean else 1)))
    hits.sort(key=lambda h: h.start)
    return hits


def excerpt(text: str, s: int, e: int, pad: int = 60) -> str:
    return text[max(0, s - pad):min(len(text), e + pad)]
