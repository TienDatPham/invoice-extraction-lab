-- Answer key table and accuracy views (GUIDE.md Part 6). Safe to run more than once. Plain ASCII on purpose.
-- Load the CSV afterwards (see GUIDE.md Step 42); this file only creates the structures.

CREATE TABLE IF NOT EXISTS answer_key (
  file             text PRIMARY KEY,
  invoice_no       text,
  supplier_name    text,
  invoice_date     text,
  currency         text,
  total_amount     text,
  expected_status  text,
  expected_outcome text,
  duplicate_of     text,
  expected_note    text
);

-- One line per saved test document: which fields match the key.
CREATE OR REPLACE VIEW extraction_check AS
SELECT
  a.file,
  d.status,
  a.expected_status,
  (d.invoice_no    IS NOT DISTINCT FROM a.invoice_no)              AS invoice_no_ok,
  (d.supplier_name IS NOT DISTINCT FROM a.supplier_name)           AS supplier_name_ok,
  (d.invoice_date  IS NOT DISTINCT FROM a.invoice_date::date)      AS invoice_date_ok,
  (d.currency      IS NOT DISTINCT FROM a.currency)                AS currency_ok,
  (d.total_amount  IS NOT DISTINCT FROM a.total_amount::numeric)   AS total_amount_ok,
  (d.status = a.expected_status)                                   AS status_ok
FROM answer_key a
JOIN documents d ON d.source_name = a.file
WHERE a.expected_outcome = 'saved';

-- One line in total: accuracy in percent.
CREATE OR REPLACE VIEW extraction_accuracy AS
SELECT
  count(*)                                                       AS documents,
  round(100.0 * avg(invoice_no_ok::int), 1)                      AS invoice_no_pct,
  round(100.0 * avg(supplier_name_ok::int), 1)                   AS supplier_name_pct,
  round(100.0 * avg(invoice_date_ok::int), 1)                    AS invoice_date_pct,
  round(100.0 * avg(currency_ok::int), 1)                        AS currency_pct,
  round(100.0 * avg(total_amount_ok::int), 1)                    AS total_amount_pct,
  round(100.0 * avg((invoice_no_ok AND supplier_name_ok AND invoice_date_ok
                     AND currency_ok AND total_amount_ok)::int), 1) AS all_fields_pct,
  round(100.0 * avg(status_ok::int), 1)                          AS status_pct
FROM extraction_check;
