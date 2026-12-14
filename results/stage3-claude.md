# Stage 3 result: Claude (full run of 30 invoices)

- Date: 2026-12-14 (execution 62)
- Model: claude-haiku-5-5, called through the Anthropic API (hosted), JSON schema output
- Workflow: 04-invoice-claude, answer key: test-data/answer-key.csv
- The query output below was pasted right after the run, before any human review, so it measures the model.

## Mismatches (checked by hand against the invoice files and the answer key)
- None. The mismatch query returned 0 rows: all five fields and the status match the answer key for all 27 non-duplicate documents.
- needs_review count is 10 as in the key, and the set is the same (status accuracy 100.0).

## Query output (before the review)

```
labdb=# SELECT * FROM run_metrics;
 execution_id | stage  |      model       |          started_at           | documents_processed | successes | failures | needs_review | avg_ms_per_doc | max_ms | input_tokens | output_tokens | cost_usd | cost_per_doc 
--------------+--------+------------------+-------------------------------+---------------------+-----------+----------+--------------+----------------+--------+--------------+---------------+----------+--------------
 62           | claude | claude-haiku-5-5 | 2026-12-14 08:14:39.511143+00 |                  30 |        30 |        0 |           10 |           1683 |   2627 |        23005 |          1933 | 0.003271 |     0.000109
(1 row)

labdb=# SELECT * FROM extraction_accuracy;
 documents | invoice_no_pct | supplier_name_pct | invoice_date_pct | currency_pct | total_amount_pct | all_fields_pct | status_pct 
-----------+----------------+-------------------+------------------+--------------+------------------+----------------+------------
        27 |          100.0 |             100.0 |            100.0 |        100.0 |            100.0 |          100.0 |      100.0
(1 row)

labdb=# SELECT * FROM extraction_check WHERE NOT (invoice_no_ok AND supplier_name_ok AND invoice_date_ok AND currency_ok AND total_amount_ok AND status_ok);
 file | status | expected_status | invoice_no_ok | supplier_name_ok | invoice_date_ok | currency_ok | total_amount_ok | status_ok 
------+--------+-----------------+---------------+------------------+-----------------+-------------+-----------------+-----------
(0 rows)
```

## Human review
- None needed: no row was corrected by hand, so these numbers are the model's own output.
