# Evaluation Results

- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Generation model: `claude-haiku-4-5-20251001`
- Retrieval: ChromaDB similarity search, k=4

## Retrieval (hit rate / MRR)

- **Hit rate**: 13/13 (100%) — expected source present in top-4
- **MRR**: 0.962

| ID | Question | Expected source | Hit | Rank |
|---|---|---|---|---|
| q01 | What is the age range for prospective stem cell donors under the AS... | stem-cell-registry-policy.pdf | ✅ | 2 |
| q02 | How long are donor records retained after the date of last clinical... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q03 | Within how many hours must a suspected data breach be reported to t... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q04 | What encryption protocol is used for data transmitted between the r... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q05 | What are the three data classification tiers used by the registry, ... | stem-cell-registry-policy.pdf | ✅ | 1 |
| q06 | How many allogeneic haematopoietic stem cell transplants did the AS... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q07 | What was the one-year overall survival rate for transplants in 2024... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q08 | Which version of PostgreSQL was the registry database migrated to d... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q09 | How many research data access requests did the registry receive in ... | transplant-outcomes-2024.pdf | ✅ | 1 |
| q10 | How many Stenotrophomonas maltophilia complex isolates were identif... | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q11 | What whole genome sequencing platform was used in this study? | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q12 | What was the in-hospital mortality rate for S. maltophilia versus n... | s41598-026-59102-9_reference.pdf | ✅ | 1 |
| q13 | What percentage of sequenced isolates carried the blaL1 resistance ... | s41598-026-59102-9_reference.pdf | ✅ | 1 |

## Not-found check (out-of-scope questions)

_Skipped — no `ANTHROPIC_API_KEY` set, or `--generate` not passed._

## Faithfulness check (optional)

_Skipped — pass `--generate --faithfulness` to run it._

## Notes / limitations

- 17 questions total (13 in-scope, 4 out-of-scope) — small enough to read by hand,
  not a statistically powered benchmark.
- `docs/s41598-026-59102-9_reference (1).pdf` is a duplicate of
  `s41598-026-59102-9_reference.pdf` already present in `docs/`; it was left out of
  ingestion for this eval so the same content isn't double-counted under two filenames.
- All three single-page PDFs retrieve almost entirely on document identity, since each
  only has one page — for `s41598-026-59102-9_reference.pdf` (16 pages), page number is
  a more meaningful part of the match.