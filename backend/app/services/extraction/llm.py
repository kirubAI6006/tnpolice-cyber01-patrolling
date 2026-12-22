"""Layer 3: Optional local Ollama LLM extractor. Strict JSON + span verification; proposals only."""
from dataclasses import dataclass
import json
import urllib.request

from pydantic import BaseModel, Field, ValidationError

from app.core.config import get_settings
from app.services.extraction.rules import normalise

PROMPT_VERSION = "extract-v1.0"
ALLOWED_TYPES = {"URL", "DOMAIN", "EMAIL", "PHONE", "UPI", "TELEGRAM", "WHATSAPP", "INSTAGRAM", "FACEBOOK", "CRYPTO_WALLET"}


class _Proposal(BaseModel):
    type: str
    value: str = Field(max_length=500)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    evidence_text: str = Field(min_length=1, max_length=500)
    confidence: float = Field(ge=0.0, le=1.0)


@dataclass
class LLMHit:
    type: str
    raw: str
    normalised: str
    start: int
    end: int
    confidence: float
    model: str
    prompt_version: str = PROMPT_VERSION


def validate_proposals(text: str, raw_json: str, model: str) -> list[LLMHit]:
    """Validate LLM JSON strictly; reject any indicator not backed by exact span in source text."""
    try:
        items = json.loads(raw_json)
        if not isinstance(items, list):
            return []
    except json.JSONDecodeError:
        return []
    out: list[LLMHit] = []
    for item in items:
        try:
            p = _Proposal.model_validate(item)
        except ValidationError:
            continue
        if p.type not in ALLOWED_TYPES or p.end > len(text) or p.start >= p.end:
            continue
        if text[p.start:p.end] != p.evidence_text:
            continue  # reject unsupported hallucinated spans
        out.append(LLMHit(p.type, p.evidence_text, normalise(p.type, p.value), p.start, p.end,
                          min(p.confidence, 0.8), model))
    return out


def extract_llm(text: str, model: str = "llama3.1:8b") -> list[LLMHit]:
    """No-LLM fallback when OLLAMA_URL unset or unavailable."""
    url = get_settings().ollama_url
    if not url or not text:
        return []
    prompt = (f"Extract cyber fraud indicators as a JSON array of "
              f"{{type,value,start,end,evidence_text,confidence}} from:\n{text[:3000]}")
    req = urllib.request.Request(
        f"{url.rstrip('/')}/api/generate",
        data=json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json"}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode())
            return validate_proposals(text, payload.get("response", "[]"), model)
    except Exception:
        return []
