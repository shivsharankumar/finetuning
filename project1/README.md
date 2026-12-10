---
language: [en, hi]
pretty_name: GlowNest Support Tickets (training course)
configs:
  - config_name: bitext_split
    data_files:
      - {split: train, path: data/interim/train.jsonl}
      - {split: validation, path: data/interim/valid.jsonl}
      - {split: test, path: data/interim/test.jsonl}
  - config_name: adverse_clean
    data_files: data/synthetic/adverse_clean.jsonl
  - config_name: adverse_judged
    data_files: data/synthetic/adverse_judged.jsonl
  - config_name: pq_raw
    data_files: data/synthetic/pq_raw.jsonl
---

# GlowNest Support Tickets

Intent classification data for a fictional Indian skincare D2C brand ("GlowNest").
Built for learning. **No real customer data.**

## Sources
- **Bitext customer-support dataset** (English): mapped to 6 GlowNest intents,
  deduped, placeholders filled, capped at 600/category, stratified 80/10/10 split.
- **Synthetic** (Hinglish / English / Devanagari): Adverse Reaction and Product Query,
  generated with a diversity grid (product, symptom, mood, language, length, style).

## Pipeline
1. Generate: `code/gen_adverse.py`, `code/gen_product_query.py` (teacher model via OpenRouter)
2. Code checks: placeholders, meta text, typography normalised
3. LLM judge: `code/judge.py` (different model family from teacher)
4. Human spot-check: stratified sample by language

## Versions
| Tag | Change |
|---|---|
| v0.2 | Bitext split + Adverse Reaction (300 raw, 288 clean) + Product Query raw (250) |

## Known issues
- "maine aapka" opens ~21% of Adverse rows
- Language weights (45/30/15/10) are an estimate, not measured from real tickets
- Bitext split test set is balanced, not production-like

## Test set
`data/interim/test.jsonl` is sealed. Hash in `data/interim/TEST_SEALED.txt`.