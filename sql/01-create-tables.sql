-- Tables for the invoice pipeline, as designed in SCOPE.md section 5.
-- Safe to run more than once (IF NOT EXISTS). Plain ASCII on purpose.

CREATE TABLE IF NOT EXISTS documents (
  id            serial PRIMARY KEY,
  content_hash  text NOT NULL UNIQUE,
  source_name   text NOT NULL,
  status        text NOT NULL CHECK (status IN ('ok', 'needs_review', 'failed')),
  invoice_no    text,
  supplier_name text,
  invoice_date  date,
  currency      text,
  total_amount  numeric(14, 2),
  note          text,
  reviewed_at   timestamptz,
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS run_log (
  id            serial PRIMARY KEY,
  document_id   integer REFERENCES documents (id),
  stage         text NOT NULL CHECK (stage IN ('stub', 'claude', 'ollama')),
  model         text,
  success       boolean NOT NULL,
  error_message text,
  duration_ms   integer,
  input_tokens  integer,
  output_tokens integer,
  cost_usd      numeric(10, 6),
  created_at    timestamptz NOT NULL DEFAULT now()
);
