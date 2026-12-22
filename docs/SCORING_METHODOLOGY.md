# Scoring Methodology

Two scores: **Payment Risk** (`payment_v1.yaml`, 16 rules) and **Website Risk** (`website_v1.yaml`).

$$
\text{risk\%} = \min\left(100,\ \frac{\sum_{\text{triggered}} w_r \cdot w_c}{\sum_{\text{applicable}} w_r \cdot w_c} \times 100\right)
$$

- Rule statuses: `OBSERVED` (triggers, full weight), `POSSIBLE` / `REQUIRES_VERIFICATION` (applicable, not triggered, flagged for review), `NOT_ESTABLISHED` (applicable, not triggered), `NOT_APPLICABLE` / missing (excluded).
- Zero applicable → `NOT_ASSESSED` (never 0% risk).
- Missing data never counts as clean.
- Evidence confidence stored separately from weight.
- LLM never alters calculation.

| Level | Range (initial demonstration thresholds — **requires authorised approval**) |
|---|---|
| LOW | 0 – <25 |
| MEDIUM | 25 – <50 |
| HIGH | 50 – <75 |
| CRITICAL | 75 – 100 |

Output per assessment: triggered count, applicable count, weighted score, total applicable weight, %, level, each rule (code, category, weight, evidence ref, explanation, status), ruleset version + SHA-256.
