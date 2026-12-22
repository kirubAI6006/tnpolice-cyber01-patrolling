# AI / ML Stack

| Component | Tech | Role | Offline? |
|---|---|---|---|
| L1 extraction | Python `re` patterns | URLs, domains, defanged URLs, email, IN/intl phone, UPI, Telegram, WhatsApp, Instagram, Facebook, crypto wallets | Yes |
| L2 context | spaCy `en_core_web_sm` + phrase matcher | "this website", "contacted on Telegram", Tamil-English cue words | Yes |
| L3 LLM | Ollama local, JSON schema output, Pydantic validation | Ambiguous mentions; proposals only | Yes (local) |
| Correlation | RapidFuzz ratio, punycode (`idna`), confusables map | Typosquat / homoglyph | Yes |
| Scoring | YAML rules + engine | Payment + website risk | Yes |
| Classification | Rule features → category; optional LLM recommendation | Recommendation only | Yes |

## Model registry fields
`name, version, kind (rules|nlp|llm), prompt_version, config_hash, registered_by, registered_at, active`.

## Prompt contract (L3)
Input: complaint text. Output JSON: `[{type, value, start, end, evidence_text, confidence}]`. Rejected if `text[start:end] != evidence_text`.

## Guardrails
- LLM disabled unless `OLLAMA_URL` set and admin enabled.
- LLM never overwrites L1 results; never computes scores.
- No cloud LLM. No training on complaint data.
