"""Layer 2: spaCy PhraseMatcher context cues (English + common Tamil-English)."""
from dataclasses import dataclass
from functools import lru_cache
import spacy
from spacy.matcher import PhraseMatcher

MODEL = ("context-nlp", "1.0")

CUES: dict[str, list[str]] = {
    "WEBSITE_CONTEXT": ["this website", "fake website", "link sent", "opened the link", "indha link", "intha website"],
    "PHONE_CONTEXT": ["he sent this number", "customer care number", "helpline number", "called from", "intha number", "phone pannanga"],
    "TELEGRAM_CONTEXT": ["contacted me on telegram", "telegram group", "telegram channel", "telegram id"],
    "PAYMENT_CONTEXT": ["payment was requested through this upi", "paid to upi", "bank account details", "transfer money", "upi anupunga", "processing fee"],
}


@dataclass
class ContextHit:
    label: str
    raw: str
    start: int
    end: int
    confidence: float = 0.75


@lru_cache
def _pipeline():
    try:
        nlp = spacy.load("en_core_web_sm", disable=["ner", "lemmatizer"])
    except OSError:
        nlp = spacy.blank("en")
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for label, phrases in CUES.items():
        matcher.add(label, [nlp.make_doc(p) for p in phrases])
    return nlp, matcher


def extract_context(text: str) -> list[ContextHit]:
    if not text:
        return []
    nlp, matcher = _pipeline()
    doc = nlp(text)
    out: list[ContextHit] = []
    for match_id, s_tok, e_tok in matcher(doc):
        span = doc[s_tok:e_tok]
        out.append(ContextHit(nlp.vocab.strings[match_id], span.text, span.start_char, span.end_char))
    return out
