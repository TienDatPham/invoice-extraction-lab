# Invoice extraction lab: n8n, Postgres, Ollama and Claude

> Written so far: the diagram and the table below. Step 57 adds the rest (summary, how to run, results, limits). Check every row against your workflow before you publish.

## How it works

The diagram follows the connections in `workflows/04-invoice-claude.json`. In the Ollama workflow the LLM and parse nodes are the Ollama ones; everything else is the same.

```mermaid
flowchart LR
  A["Invoice text files"] --> B["Read Invoice Files<br/>Extract Text"]
  B --> C["Hash Text<br/>SHA256"]
  C --> D{"Loop Over Items<br/>one document at a time"}
  D -- "loop" --> E["Start Timer"]
  E --> F["LLM extraction<br/>Ollama or Claude"]
  F -- "success" --> G["Parse output"]
  F -- "error" --> H["Mark Failed"]
  G --> I["Stop Timer"]
  H --> I
  I --> D
  D -- "done" --> J["Validate rules"]
  J --> K["Save Document<br/>skip duplicates by hash"]
  K -- "success" --> L["Log run"]
  K -- "database error" --> M["Log Failed Run"]
  K --> DB1[("Postgres: documents")]
  L --> DB2[("Postgres: run_log")]
  M --> DB2
  DB1 --> N["Human review with SQL"]
  DB1 --> O["SQL views: accuracy vs answer key"]
  DB2 --> P["SQL view: run_metrics"]
```

## Which steps are deterministic and which use an LLM

The table follows the nodes of the workflow `workflows/04-invoice-claude.json`. The Ollama workflow (`03-invoice-ollama.json`) is the same except for the two nodes marked LLM and parse.

| Step (n8n node) | Kind | Why |
| --- | --- | --- |
| Manual start (`When clicking 'Execute workflow'`) | person | a person starts a run |
| `Read Invoice Files`, `Extract Text` | deterministic | the same file always gives the same text |
| `Hash Text` (SHA256) | deterministic | an exact fingerprint of the text, used for the duplicate check |
| `Loop Over Items`, `Start Timer`, `Stop Timer` | deterministic | control flow, one document at a time, and the time measurement |
| **`Claude Extract`** (Ollama: `Ollama Extract`) | **LLM** | invoice layouts, date styles and wording vary, which fixed rules handle badly; the answer is forced into a JSON schema of five fields |
| `Parse Claude Output` (Ollama: `Parse Ollama Output`) | deterministic | turns the model's JSON into fields, reads the token counts and the cost, and marks the document as failed if the JSON is bad |
| `Mark Failed` | deterministic | the model call failed after its retries; the document is kept and marked |
| `Validate` | deterministic | exact rules check what the model returned: all five fields present, a real date that is not in the future, a total above 0, a currency from a short list, only letters, digits and dashes in the invoice number. A failed rule gives status `needs_review`; a failed extraction gives `failed` |
| `Save Document` | deterministic | one SQL statement; `ON CONFLICT` on the content hash gives one row per document, and only `failed` rows may be overwritten on a re-run |
| `Log run`, `Log Failed Run` | deterministic | one row per document with model, time, tokens and cost, so both models are measured the same way |
| Human review | person | a reviewer corrects `needs_review` rows with SQL and sets `status = ok` and `reviewed_at` |
| `run_metrics`, `extraction_check`, `extraction_accuracy` (SQL views) | deterministic | counts and exact comparison with the answer key |

**The idea in one sentence:** the LLM is used only where the input varies in form, and everything around it is exact rules, because the model can be wrong and the rules check it.

**What the rules cannot do.** They catch values that cannot be right (a negative total) but not values that look right and are wrong (a customer's name returned as the supplier). In the Ollama run, three such documents were saved as `ok` (see `REPORT.md`, sections 6 and 7).

## Run it without n8n

`eval/run_eval.py` sends the 27 test invoices to Claude with the same prompt and JSON schema as the workflow, applies the same validation rules, and scores the result against `test-data/answer-key.csv`.

```powershell
py -m pip install -r eval\requirements.txt
$env:ANTHROPIC_API_KEY = "sk-ant-..."   # your key, for this window only; never put it in a file
py eval\run_eval.py                     # default model claude-haiku-5-5; or: py eval\run_eval.py <model>
```

A full run costs about $0.003. It prints the accuracy per field, the status accuracy, time per document, tokens, cost and the list of mismatching files.
