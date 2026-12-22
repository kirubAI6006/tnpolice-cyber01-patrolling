"""Explainable rule scoring from versioned YAML. No eval(). LLM never touches this."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import hashlib

import yaml

from app.services.scoring.evaluator import eval_expr

RULES_DIR = Path(__file__).resolve().parents[3] / "scoring_rules"
TRIGGERING = {"OBSERVED"}
APPLICABLE = {"OBSERVED", "POSSIBLE", "REQUIRES_VERIFICATION", "NOT_ESTABLISHED"}


@lru_cache
def load_ruleset(score_type: str) -> dict:
    p = RULES_DIR / f"{score_type.lower()}_v1.yaml"
    raw = p.read_bytes()
    data = yaml.safe_load(raw)
    data["sha256"] = hashlib.sha256(raw).hexdigest()
    codes = [r["code"] for r in data["rules"]]
    assert len(codes) == len(set(codes)), "duplicate rule codes"
    for r in data["rules"]:
        assert r["category"] in data["categories"], f"unknown category {r['category']}"
        assert 0 < float(r["weight"]) <= 10
    return data


@dataclass
class FlagResult:
    rule_code: str
    category: str
    title: str
    weight: float
    category_weight: float
    status: str
    triggered: bool
    evidence_ref: str | None
    confidence: str | None
    explanation: str


def level_for(pct: float | None, thresholds: dict) -> str:
    if pct is None:
        return "NOT_ASSESSED"
    for lvl in ("CRITICAL", "HIGH", "MEDIUM"):
        if pct >= thresholds[lvl]:
            return lvl
    return "LOW"


def assess(score_type: str, observations: dict[str, dict]) -> dict:
    """observations: {rule_code: {status, evidence_ref?, confidence?, note?}}. Missing = NOT_APPLICABLE (excluded)."""
    rs = load_ruleset(score_type)
    flags: list[FlagResult] = []
    num = den = 0.0
    trig = app = 0
    for r in rs["rules"]:
        o = observations.get(r["code"], {})
        st = o.get("status", "NOT_APPLICABLE")
        cw = float(rs["categories"][r["category"]])
        w = float(r["weight"])
        ctx = {**o, "status": st}
        is_app = (st in APPLICABLE) and eval_expr(r.get("applies_if"), ctx)
        is_trig = is_app and (eval_expr(r.get("triggers_if"), ctx) if r.get("triggers_if") else (st in TRIGGERING))
        if is_app:
            app += 1
            den += w * cw
        if is_trig:
            trig += 1
            num += w * cw
        flags.append(FlagResult(r["code"], r["category"], r["title"], w, cw, st, is_trig,
                                o.get("evidence_ref"), o.get("confidence"),
                                o.get("note") or (r["explain"] if is_trig else f"Status {st}")))
    pct = None if den == 0 else round(min(100.0, num / den * 100), 2)
    return {"score_type": score_type.upper(), "triggered_count": trig, "applicable_count": app,
            "weighted_score": round(num, 3), "total_applicable_weight": round(den, 3),
            "percentage": pct, "level": level_for(pct, rs["thresholds"]),
            "ruleset_version": rs["version"], "ruleset_sha256": rs["sha256"],
            "thresholds_note": rs.get("thresholds_note", ""), "flags": flags}


def update_rule_weights(score_type: str, weights: dict[str, float], new_version: str) -> dict:
    """Validate and persist updated rule weights to YAML + return new ruleset metadata."""
    p = RULES_DIR / f"{score_type.lower()}_v1.yaml"
    data = yaml.safe_load(p.read_bytes())
    valid_codes = {r["code"] for r in data["rules"]}
    for code, w in weights.items():
        if code not in valid_codes:
            raise ValueError(f"Unknown rule code: {code}")
        if not (0 < float(w) <= 10):
            raise ValueError(f"Weight for {code} must be in (0, 10]")
    for r in data["rules"]:
        if r["code"] in weights:
            r["weight"] = round(float(weights[r["code"]]), 2)
    data["version"] = new_version.strip()[:32]
    dumped = yaml.safe_dump(data, sort_keys=False)
    p.write_text(dumped, encoding="utf-8")
    load_ruleset.cache_clear()
    return load_ruleset(score_type)
