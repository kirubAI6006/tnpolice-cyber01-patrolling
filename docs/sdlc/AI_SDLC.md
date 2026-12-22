# AI SDLC — Lifecycle for AI Components

AI = bounded, inspectable services. Rules first, NLP for context, local LLM optional and advisory.

```mermaid
flowchart LR
  A[Problem framing] --> B[Data: synthetic gold set] --> C[Design: rules / NLP / LLM layers]
  C --> D[Build + prompt versioning] --> E[Evaluate P/R/F1, FPR] --> F[Human review gate]
  F --> G[Release: model_registry entry] --> H[Monitor drift + reviewer overrides] --> B
```

| Stage | Activities | Artifacts | Gate |
|---|---|---|---|
| 1. Framing | Define task (extraction, classification), harms, non-goals (no guilt/ownership inference) | `AI_MODEL_CARD.md` | Ethics/legal review |
| 2. Data | Synthetic labelled set: URLs, defanged URLs, UPI, phones, emails, social handles, Tamil-English, negatives | `backend/tests/gold/*.jsonl` | No real complaint data |
| 3. Design | L1 regex · L2 spaCy context · L3 Ollama JSON schema; merge w/ spans | `services/extraction/*` | Design review |
| 4. Build | Prompt templates versioned (`prompt_version`), Pydantic output validation, no-LLM fallback | `model_registry` rows | Unit tests |
| 5. Evaluate | Per-type precision, recall, F1, FPR; confusion on classifier | `TEST_AND_ACCEPTANCE_REPORT.md` | Metrics measured, not claimed |
| 6. Human gate | Every classification = recommendation; reviewer confirms | `human_verifications` | No auto-finalise |
| 7. Release | Register model name/version/prompt/config hash | `model_registry` | Admin approval + audit event |
| 8. Monitor | Override rate, reject rate per category, extraction review rejections | Dashboard metrics | Retrain/re-tune trigger thresholds |

## Rules
- No complaint data to external AI services. Ollama local only.
- No training/fine-tuning on complaint data by default.
- LLM never computes risk score. Rules compute; LLM may explain.
- Every AI output exposes: inputs refs, features, rules, model+version, prompt version, confidence, limitations, review state.
- Unsupported LLM indicators (no span in source text) rejected.

## Evaluation commands
```bash
cd backend && pytest tests/test_extraction.py -q
python -m app.services.extraction.evaluate tests/gold/extraction_gold.jsonl
```
