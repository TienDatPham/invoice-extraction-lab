# Stage 2 result: Ollama, second model (full run of 30 invoices)

- Date: 2026-12-16 (execution 65)
- Model: llama3.2:3b, run by Ollama in Docker on the laptop (CPU only), temperature 0
- Workflow: 03-invoice-ollama (only `model` in `Start Timer` changed), answer key: test-data/answer-key.csv
- The query output below was pasted by the author right after the run, before any human review, so it measures the model. The values in the mismatch list were read from the `documents` table (no row was reviewed or corrected).

## Mismatches (checked against the answer key)
- invoice-02: total_amount saved as -89.90 instead of 89.90; the rule "total above 0" set needs_review (expected ok).
- invoice-06: currency and total_amount are empty (expected USD, 1500.00); status needs_review (expected ok).
- invoice-09, invoice-10: supplier_name has " - Accounts Receivable" added ("Fernhill Garden Centre - Accounts Receivable", "Copperleaf Studio - Accounts Receivable"); both saved as ok.
- invoice-15: invoice_no is "INVOICE" (expected empty); saved as ok (expected needs_review).
- invoice-16: invoice_date is 2023-01-01 (expected empty); saved as ok (expected needs_review).
- invoice-21, invoice-23: total_amount saved as -150000.00 and -99.00 (expected 150000.00 and 99.00). The status is still right (needs_review), because the currency is not allowed.
- invoice-30: the email has no supplier name; the model wrote "Accounts team" and status was ok (expected needs_review).
- needs_review count is 9 (the key expects 10), and the set differs: 02 and 06 flagged by mistake, 15, 16 and 30 missed.
- Mismatch reasons (negative sign, added suffix, invented value) are read from the saved values; the results do not show why the model did it.

## Query output (before the review)

```
labdb=# SELECT * FROM run_metrics;
 execution_id | stage  |    model    |          started_at           | documents_processed | successes | failures | needs_review | avg_ms_per_doc | max_ms | input_tokens | output_tokens | cost_usd | cost_per_doc 
--------------+--------+-------------+-------------------------------+---------------------+-----------+----------+--------------+----------------+--------+--------------+---------------+----------+--------------
 65           | ollama | llama3.2:3b | 2026-12-16 07:22:50.949605+00 |                  30 |        30 |        0 |            9 |           5714 |  16953 |         6423 |          1651 | 0.000000 |     0.000000
(1 row)

labdb=# SELECT * FROM extraction_accuracy;
 documents | invoice_no_pct | supplier_name_pct | invoice_date_pct | currency_pct | total_amount_pct | all_fields_pct | status_pct 
-----------+----------------+-------------------+------------------+--------------+------------------+----------------+------------
        27 |           96.3 |              88.9 |             96.3 |         96.3 |             85.2 |           66.7 |       81.5
(1 row)

labdb=# SELECT * FROM extraction_check WHERE NOT (invoice_no_ok AND supplier_name_ok AND invoice_date_ok AND currency_ok AND total_amount_ok AND status_ok);
      file      |    status    | expected_status | invoice_no_ok | supplier_name_ok | invoice_date_ok | currency_ok | total_amount_ok | status_ok 
----------------+--------------+-----------------+---------------+------------------+-----------------+-------------+-----------------+-----------
 invoice-02.txt | needs_review | ok              | t             | t                | t               | t               | f               | f
 invoice-06.txt | needs_review | ok              | t             | t                | t               | f               | f               | f
 invoice-09.txt | ok           | ok              | t             | f                | t               | t               | t               | t
 invoice-10.txt | ok           | ok              | t             | f                | t               | t               | t               | t
 invoice-15.txt | ok           | needs_review    | f             | t                | t               | t               | t               | f
 invoice-16.txt | ok           | needs_review    | t             | t                | f               | t               | t               | f
 invoice-21.txt | needs_review | needs_review    | t             | t                | t               | t               | f               | t
 invoice-23.txt | needs_review | needs_review    | t             | t                | t               | t               | f               | t
 invoice-30.txt | ok           | needs_review    | t             | f                | t               | t               | t               | f
(9 rows)
```

## Human review
- None: no row was corrected by hand, so these numbers are the model's own output.
