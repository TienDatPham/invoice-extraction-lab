-- Metrics per run (GUIDE.md Part 5). Safe to run more than once. Plain ASCII on purpose.

-- One workflow execution = one run. All run_log rows of an execution share its id.
ALTER TABLE run_log ADD COLUMN IF NOT EXISTS execution_id text;

-- One row per execution: counts, time, tokens, cost, and how many documents need review.
CREATE OR REPLACE VIEW run_metrics AS
SELECT
  r.execution_id,
  r.stage,
  r.model,
  min(r.created_at)                                  AS started_at,
  count(*)                                           AS documents_processed,
  count(*) FILTER (WHERE r.success)                  AS successes,
  count(*) FILTER (WHERE NOT r.success)              AS failures,
  count(DISTINCT d.id) FILTER (WHERE d.status = 'needs_review') AS needs_review,
  round(avg(r.duration_ms))                          AS avg_ms_per_doc,
  max(r.duration_ms)                                 AS max_ms,
  sum(r.input_tokens)                                AS input_tokens,
  sum(r.output_tokens)                               AS output_tokens,
  sum(r.cost_usd)                                    AS cost_usd,
  round(sum(r.cost_usd) / count(*), 6)               AS cost_per_doc
FROM run_log r
LEFT JOIN documents d ON d.id = r.document_id
GROUP BY r.execution_id, r.stage, r.model;
