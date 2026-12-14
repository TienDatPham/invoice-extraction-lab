# Evaluation report: local and hosted LLM for invoice extraction

> Sections 1 to 8 were drafted from `results/stage2-ollama.md`, `results/stage3-claude.md` and `results/comparison.md`. Section 9 (conclusion) is for the author to write. Read every sentence against those files, then delete this note.

## 1. Question
Can a small local model (Ollama, `gemma3:4b`) replace a hosted model (Claude Haiku 5.5) for extracting five fields from invoice text, and what does it cost in accuracy and speed?

## 2. Setup
**Workflow (n8n, Postgres).** Plain-text invoices are read from a folder, the text is extracted, and a SHA256 hash of the text is computed. A loop sends one document at a time to the model, with a timer around the call. The model's JSON is parsed, then checked by fixed validation rules, saved to a Postgres table (one row per document, a unique hash prevents duplicates) and logged (model, time, tokens, cost) in a second table. A failed call is marked `failed` and retried on the next run. A person can correct `needs_review` rows by hand.

**Task for the model.** Return exactly five fields: invoice number, supplier name, invoice date, currency and total amount. The instructions say, among other things, that the supplier is the company that issued the invoice, that a missing field must be `null`, and that the model must never guess a value.

**The two models.** Both received the same system prompt and the same JSON schema (all five fields required, `null` allowed). Only the request format differs.

| | Ollama | Claude |
| --- | --- | --- |
| Model | `gemma3:4b` | `claude-haiku-5-5` |
| Where it runs | Docker on the author's laptop (Ryzen 7 H 260, 32 GB RAM), CPU only | Anthropic's API |
| Settings | `temperature: 0`, model kept in memory between calls | `effort: low`, `max_tokens: 4000` |
| Run | 10 Dec 2026, execution 56 | 14 Dec 2026, execution 62 |

## 3. Test set
30 synthetic invoices in plain text (English), all invented. The answer key (`test-data/answer-key.csv`) was written by a script from the same data as the files, and the author checked 6 files against it by hand (invoice-09, 14, 15, 21, 29, 30); they match.

| Group | Files | Count |
| --- | --- | --- |
| Valid, expected `ok` | 01 to 14, 24, 25, 29 | 17 |
| Missing a field (invoice number, date, total or supplier) | 15, 16, 17, 30 | 4 |
| Future date | 18 | 1 |
| Total not above 0 (credit note) | 19 | 1 |
| Invalid characters in the invoice number | 20 | 1 |
| Currency not allowed (JPY, CHF, GBP) | 21, 22, 23 | 3 |
| Exact duplicates of 02, 07, 11 | 26, 27, 28 | 3 |

The files use five layouts (plain invoice, invoice with subtotal and tax, an email, a short key-value list, a noisy invoice with due date, purchase order number and bank details) and several date and amount styles. 27 documents are saved and checked; the 3 duplicates are ignored by the hash. 10 of the 27 are expected to go to `needs_review`. (Source: `test-data/README.md`.)

## 4. Measures
- Accuracy per field and the share of documents with all five fields correct. Values are compared exactly, so a different spelling of a supplier name counts as wrong.
- The share of documents with the status the key expects (`ok` or `needs_review`).
- Average and slowest time per document, tokens, and cost (from the run log).
- How many documents were sent to review.

Validation rules: all five fields present; invoice date is a real date and not in the future; total above 0; currency is EUR, USD or VND; invoice number has only letters, digits and dashes. Any failed rule gives `needs_review`. (Source: `SCOPE.md`, sections 3 and 6.)

## 5. Results
The Ollama figures were taken before one row was corrected by hand, so they measure the model.

| Measure | Ollama `gemma3:4b` | Claude `claude-haiku-5-5` |
| --- | --- | --- |
| `invoice_no` correct | 100% | 100% |
| `supplier_name` correct | 88.9% | 100% |
| `invoice_date` correct | 100% | 100% |
| `currency` correct | 100% | 100% |
| `total_amount` correct | 96.3% | 100% |
| All five fields correct | 85.2% | 100% |
| Status as the key expects | 92.6% | 100% |
| Documents in `needs_review` | 10 (wrong set) | 10 (right set) |
| Average time per document | 9.2 s | 1.7 s |
| Slowest document | 11.6 s | 2.6 s |
| Cost of the run | 0 | $0.0033 |
| Where the text goes | stays on the laptop | is sent to the provider |

(Source: `results/comparison.md`, from `results/stage2-ollama.md` and `results/stage3-claude.md`.)

On these 30 files Claude was about 5.5 times faster (9241 ms against 1683 ms per document). Extrapolated linearly, 1000 documents would take about 2.6 hours with Ollama and about 28 minutes (at about $0.11) with Claude. This is arithmetic on the measured averages, not a measurement.

## 6. Errors
Claude made no mistakes on the 27 checked documents. Ollama made four, and in each case the key was right and the model was wrong:

- **invoice-09 and invoice-29:** the supplier was read from the "BILL TO" line ("Sample Customer Ltd", the customer) instead of the company that issued the invoice. Both were saved as `ok`.
- **invoice-14:** the total came back as -23500000.00 instead of 23500000.00. The validation rule "total above 0" caught it and sent the document to review, although the key expects `ok`. Inference: the prompt tells the model to give a negative number for a credit note, and the model may have applied that rule wrongly; the results do not show the cause.
- **invoice-30:** the email contains no supplier name, but the model wrote "Accounts team" (the signature) and the document was saved as `ok`. The instructions said to use `null` and never to guess. The key expects `needs_review`.

(Source: `results/stage2-ollama.md`, mismatch list.)

## 7. What the validation rules did
- **They caught the impossible value.** The negative total in invoice-14 was stopped by the rule "total above 0".
- **They missed plausible wrong values.** Invoices 09, 29 and 30 were saved as `ok` with a wrong supplier, because "Sample Customer Ltd" and "Accounts team" are valid-looking names and no rule can tell they are wrong. Rules catch values that cannot be right, not values that look right but are not.
- **The count of documents sent to review looked right and was not.** Ollama sent 10 documents to review, as the key expects, but the set was wrong: invoice-14 went there by mistake and invoice-30 was missed. The status accuracy (92.6%) shows this; the count alone hides it.
- **The error path worked with both models.** With Ollama stopped (10 Dec) and with a wrong Claude model name (14 Dec), the call failed after its retries, the document was saved as `failed` with the error in the note and in the run log, and a re-run with the model available replaced the row with the real result.

## 8. Limits
- One run per model, so run-to-run variation is not measured. The local model is not fully repeatable even at `temperature: 0`: two 5-file runs wrote 363 and 360 tokens.
- Only the smallest Claude model and one local model were tested, on one machine (laptop, Docker, CPU). A bigger Claude model, another local model, or a machine with a graphics card could give different results.
- 27 checked documents, synthetic and generated by a script. A result of 100% here does not mean 100% on real invoices, which can be messier. Both models used the same prompt, and the prompt was not tuned for either.
- The answer key was written by a script from the same data as the files, and the author spot-checked 6 files by hand, not all 30.
- Time was measured per document inside the workflow. For Claude it includes the network call; for Ollama the model was kept in memory, so loading time is mostly not included. Token counts are not comparable between the two models, because each counts tokens in its own way.
- Cost: the local model has no per-call cost, but electricity and hardware were not measured.

## 9. Conclusion
- The decision for which model to use depends on the situation:
    - If the documents can leave the machine: hosted model (Claude) - more accurate, faster and very small cost
    - If the documents must stay in the machine: local model (Ollama) - usable for some field, need extra rule/ human review
- All mistakes of the local models are about supplier name, with the accuracy of 88.9%. The result comes from limited runs, only 1 local model on 1 machine with small set of synthetic test data -> It shows direction, not guarantee that hosted model better than local one.
- Next test: add rules; larger local model; harder documents