# Comparison: Ollama gemma3:4b and llama3.2:3b vs Claude Haiku 5.5 (30 synthetic invoices)

Date: 2026-12-14; the `llama3.2:3b` column was added on 2026-12-16. Sources: `results/stage2-ollama.md` (Ollama `gemma3:4b`, 10 Dec 2026, execution 56), `results/stage2-ollama-llama3.2-3b.md` (Ollama `llama3.2:3b`, 16 Dec 2026, execution 65) and `results/stage3-claude.md` (Claude, 14 Dec 2026, execution 62). Same 30 files, same answer key (`test-data/answer-key.csv`), same system prompt and JSON schema. The Ollama numbers were taken before invoice-14 was corrected by hand, so they measure the model.

## Table

| Measure | Ollama `gemma3:4b` | Ollama `llama3.2:3b` | Claude `claude-haiku-5-5` | Source |
| --- | --- | --- | --- | --- |
| Documents checked against the key | 27 | 27 | 27 | `extraction_accuracy` (30 files minus 3 exact duplicates) |
| `invoice_no` correct | 100% | 96.3% | 100% | `extraction_accuracy` |
| `supplier_name` correct | 88.9% | 88.9% | 100% | `extraction_accuracy` |
| `invoice_date` correct | 100% | 96.3% | 100% | `extraction_accuracy` |
| `currency` correct | 100% | 96.3% | 100% | `extraction_accuracy` |
| `total_amount` correct | 96.3% | 85.2% | 100% | `extraction_accuracy` |
| All five fields correct | 85.2% | 66.7% | 100% | `extraction_accuracy` |
| Status as the key expects | 92.6% | 81.5% | 100% | `extraction_accuracy` |
| Documents in `needs_review` | 10 (wrong set: 14 flagged by mistake, 30 missed) | 9 (wrong set: 02 and 06 flagged by mistake; 15, 16, 30 missed) | 10 (the right set) | `run_metrics`, mismatch query |
| Average time per document | 9241 ms | 5714 ms | 1683 ms | `run_metrics` |
| Slowest document | 11615 ms | 16953 ms | 2627 ms | `run_metrics` |
| Tokens read / written, whole run | 6880 / 2156 | 6423 / 1651 | 23005 / 1933 | `run_metrics` |
| Tokens read / written, per document (total / 30) | about 229 / 72 | about 214 / 55 | about 767 / 64 | arithmetic on `run_metrics` |
| Cost of the run | 0 | 0 | $0.003271 | `run_metrics` |
| Where the text goes | stays on the laptop | stays on the laptop | is sent to Anthropic's servers | design |

Ollama ran in Docker on the laptop (CPU only), with `temperature: 0`. Claude ran through the API with `effort: low`.

Token counts are not comparable between Ollama and Claude: each model counts tokens in its own way, and Claude's count also includes the JSON schema. (Inference: the schema is part of the input; the results files do not state this.)

## Differences per document

Only files where at least one model differs from the key are listed.

| File | What the key says | Ollama `gemma3:4b` | Ollama `llama3.2:3b` | Claude `claude-haiku-5-5` |
| --- | --- | --- | --- | --- |
| invoice-02 | total 89.90 USD, status ok | matches the key | total -89.90; the rule "total above 0" set `needs_review` | matches the key |
| invoice-06 | currency USD, total 1500.00, status ok | matches the key | currency and total empty; `needs_review` | matches the key |
| invoice-09 | supplier Fernhill Garden Centre | supplier "Sample Customer Ltd" (the BILL TO customer), status ok | supplier "Fernhill Garden Centre - Accounts Receivable", status ok | matches the key |
| invoice-10 | supplier Copperleaf Studio | matches the key | supplier "Copperleaf Studio - Accounts Receivable", status ok | matches the key |
| invoice-14 | total 23500000.00 VND, status ok | total -23500000.00; the rule "total above 0" set `needs_review` | matches the key | matches the key |
| invoice-15 | invoice number empty, status `needs_review` | matches the key | invoice number "INVOICE", status ok | matches the key |
| invoice-16 | invoice date empty, status `needs_review` | matches the key | invoice date 2023-01-01, status ok | matches the key |
| invoice-21 | total 150000.00 JPY, status `needs_review` | matches the key | total -150000.00 (status still `needs_review`, because JPY is not allowed) | matches the key |
| invoice-23 | total 99.00 GBP, status `needs_review` | matches the key | total -99.00 (status still `needs_review`, because GBP is not allowed) | matches the key |
| invoice-29 | supplier Saffron Lane Bakery | supplier "Sample Customer Ltd" (the BILL TO customer), status ok | matches the key | matches the key |
| invoice-30 | supplier empty (email without a supplier name), status `needs_review` | supplier "Accounts team" (the signature), status ok | supplier "Accounts team", status ok | matches the key |

Sources: the mismatch lists in `stage2-ollama.md` and `stage2-ollama-llama3.2-3b.md` (the `llama3.2:3b` values were read from the `documents` table), the key rows in `answer-key.csv`, and the empty mismatch query in `stage3-claude.md` (every field and the status of all 27 documents equal the key, so Claude matches on all files above). "Matches the key" for an Ollama model means the file is not in its mismatch list.

## Extrapolation (arithmetic on the measured averages, an estimate)
- Time: 1000 documents take about 2.6 hours with Ollama `gemma3:4b` (9241 ms x 1000 = 9241 s), about 1.6 hours with Ollama `llama3.2:3b` (5714 s) and about 28 minutes with Claude (1683 ms x 1000 = 1683 s). Claude is about 5.5 times faster than `gemma3:4b` (9241 / 1683) and about 3.4 times faster than `llama3.2:3b` (5714 / 1683).
- Cost: Claude's measured cost per document is $0.000109, so about $0.11 per 1000 documents. Ollama has no per-call cost (electricity is not measured).
- This assumes the time per document stays the same. It ignores rate limits, longer documents and changes in price.

## What this table cannot tell you
- One run per model. Run-to-run variation is not measured: the two Ollama 5-file runs wrote 363 and 360 tokens with `temperature: 0`, so the local model does not give identical output every time.
- Only the smallest Claude model was tested; a bigger one was not run.
- Two local models (both small, 3 to 4 billion parameters) on one machine (laptop, Docker, CPU). The faster model (`llama3.2:3b`) was the less accurate one, but this does not show that speed and accuracy always trade off.
- 27 checked documents, synthetic and generated by a script. 100% on this set does not mean 100% on real invoices.
- The answer key was spot-checked by hand on a few files only: Spot-checked on 2026-12-14: invoice-09, 14, 15, 21, 29, 30 match the key.
