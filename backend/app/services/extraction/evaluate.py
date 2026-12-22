"""Evaluate extraction precision, recall, F1, and false-positive rate on a JSONL gold dataset."""
from collections import defaultdict
import json
from pathlib import Path
import sys

from app.services.extraction.rules import extract


def evaluate_file(path: Path) -> dict:
    tp = fp = fn = neg_total = neg_fp = 0
    per_type: dict[str, dict[str, int]] = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for r in rows:
        gold = {(t, v) for t, v in r["expected"]}
        pred = {(h.type, h.normalised) for h in extract(r["text"])}
        if not gold:
            neg_total += 1
            if pred:
                neg_fp += 1
        for x in pred & gold:
            tp += 1
            per_type[x[0]]["tp"] += 1
        for x in pred - gold:
            fp += 1
            per_type[x[0]]["fp"] += 1
        for x in gold - pred:
            fn += 1
            per_type[x[0]]["fn"] += 1

    def metrics(t, f_p, f_n):
        p = t / (t + f_p) if (t + f_p) else 1.0
        rec = t / (t + f_n) if (t + f_n) else 1.0
        f1 = 2 * p * rec / (p + rec) if (p + rec) else 0.0
        return {"tp": t, "fp": f_p, "fn": f_n, "precision": round(p, 4), "recall": round(rec, 4), "f1": round(f1, 4)}

    return {
        "dataset": path.name,
        "samples": len(rows),
        "overall": metrics(tp, fp, fn),
        "negative_fpr": round(neg_fp / neg_total, 4) if neg_total else 0.0,
        "per_type": {k: metrics(v["tp"], v["fp"], v["fn"]) for k, v in sorted(per_type.items())},
    }


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "tests/gold/extraction_gold.jsonl"
    print(json.dumps(evaluate_file(p), indent=2))
