 execution_id | stage  |      model       |          started_at           | documents_processed | successes | failures | needs_review | avg_ms_per_doc | max_ms | input_tokens | output_tokens | cost_usd | cost_per_doc 
--------------+--------+------------------+-------------------------------+---------------------+-----------+----------+--------------+----------------+--------+--------------+---------------+----------+--------------
 62           | claude | claude-haiku-5-5 | 2026-12-14 08:14:39.511143+00 |                  30 |        30 |        0 |           10 |           1683 |   2627 |        23005 |          1933 | 0.003271 |     0.000109
(1 row)

 documents | invoice_no_pct | supplier_name_pct | invoice_date_pct | currency_pct | total_amount_pct | all_fields_pct | status_pct 
-----------+----------------+-------------------+------------------+--------------+------------------+----------------+------------
        27 |          100.0 |             100.0 |            100.0 |        100.0 |            100.0 |          100.0 |      100.0
(1 row)

 file | status | expected_status | invoice_no_ok | supplier_name_ok | invoice_date_ok | currency_ok | total_amount_ok | status_ok 
------+--------+-----------------+---------------+------------------+-----------------+-------------+-----------------+-----------
(0 rows)

