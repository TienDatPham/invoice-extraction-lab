# Stage 2 result: Ollama (full run of 30 invoices)

- Date: 2026-12-10 (execution 56)
- Model: gemma3:4b, run by Ollama in Docker on the laptop (CPU only), temperature 0
- Workflow: 03-invoice-ollama, answer key: test-data/answer-key.csv
- The query output below was pasted by author right after the run, before any human review, so it measures the model, not the corrections.

## Mismatches (checked by hand against the invoice files and the answer key)
- invoice-09, invoice-29: supplier_name taken from the BILL TO line ("Sample Customer Ltd") instead of the issuer.
- invoice-14: total_amount saved as -23500000.00 instead of 23500000.00; the rule "total_amount above 0" set status needs_review (expected ok).
- invoice-30: the email has no supplier name; the model wrote "Accounts team" (the signature) and status was ok (expected needs_review).
- In all four the model is wrong, not the answer key.
- needs_review count is 10 as in the key, but the set differs: 14 flagged by mistake, 30 missed.

## Query output (before the review)

```
labdb=# SELECT * FROM run_metrics;
 execution_id | stage  |   model   |          started_at           | documents_processed | successes | failures | needs_review | avg_ms_per_doc | max_ms | input_tokens | output_tokens | cost_usd | cost_per_doc 
--------------+--------+-----------+-------------------------------+---------------------+-----------+----------+--------------+----------------+--------+--------------+---------------+----------+--------------
 56           | ollama | gemma3:4b | 2026-12-10 07:38:40.481582+00 |                  30 |        30 |        0 |           10 |           9241 |  11615 |         6880 |          2156 | 0.000000 |     0.000000
(1 row)

labdb=# SELECT * FROM extraction_accuracy;
 documents | invoice_no_pct | supplier_name_pct | invoice_date_pct | currency_pct | total_amount_pct | all_fields_pct | status_pct 
-----------+----------------+-------------------+------------------+--------------+------------------+----------------+------------
        27 |          100.0 |              88.9 |            100.0 |        100.0 |             96.3 |           85.2 |       92.6
(1 row)

labdb=# SELECT * FROM extraction_check WHERE NOT (invoice_no_ok AND supplier_name_ok AND invoice_date_ok AND currency_ok AND total_amount_ok AND status_ok);
      file      |    status    | expected_status | invoice_no_ok | supplier_name_ok | invoice_date_ok | currency_ok | total_amount_ok | status_ok 
----------------+--------------+-----------------+---------------+------------------+-----------------+-------------+-----------------+-----------
 invoice-09.txt | ok           | ok              | t             | f                | t               | t           | t               | t
 invoice-14.txt | needs_review | ok              | t             | t                | t               | t           | f               | f
 invoice-29.txt | ok           | ok              | t             | f                | t               | t           | t               | t
 invoice-30.txt | ok           | needs_review    | t             | f                | t               | t           | t               | f
```

## Human review (Step 43)
- invoice-14 was corrected by hand in the database (total_amount 23500000.00, status ok, reviewed_at 2026-12-10 08:59 UTC, read from `documents`). Running the accuracy queries again after this shows the correction, not the model's output, so the numbers above are the ones to compare with Claude.
