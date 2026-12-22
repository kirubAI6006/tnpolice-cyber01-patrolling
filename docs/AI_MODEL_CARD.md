# AI Model Card

| Field | Value |
|---|---|
| System | CPDI hybrid extraction + classification |
| Components | `rules-extractor v1.0` (regex), `context-nlp` (spaCy, pending), `llm-advisor` (Ollama, optional, pending), `rule-classifier v1.0` |
| Intended use | Assist authorised officers to find digital indicators in complaint narratives and prioritise review |
| Out of scope | Determining guilt, attributing ownership, automated enforcement, sending notices |
| Training data | None. Rule-based. No training on complaint data |
| Evaluation data | Synthetic gold set `backend/tests/gold/` |
| Metrics | Measured per run; see TEST_AND_ACCEPTANCE_REPORT. No unmeasured accuracy claims |
| Known limits | Tamil script/transliteration coverage partial; obfuscated numbers; images not OCR'd |
| Human oversight | Every classification requires reviewer action; AI and human outcomes stored separately |
| Versioning | `model_registry` row per component; `prompt_version` for LLM |
