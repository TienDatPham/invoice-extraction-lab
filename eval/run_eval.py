import csv, json, os, re, sys, time
from datetime import date
import requests

HERE = os.path.dirname(os.path.abspath(__file__))        # the eval folder
ROOT = os.path.dirname(HERE)                              # the lab folder
INV_DIR = os.path.join(ROOT, "test-data", "invoices")
KEY_CSV = os.path.join(ROOT, "test-data", "answer-key.csv")

SYSTEM = open(os.path.join(HERE, "prompt.txt"), encoding="utf-8").read().strip()
SCHEMA = json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))
FIELDS = ["invoice_no", "supplier_name", "invoice_date", "currency", "total_amount"]
# print(len(SYSTEM), list(SCHEMA["properties"]))

def load_key():
    key = {}
    with open(KEY_CSV, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["expected_outcome"] != "saved":        # the 3 duplicates are skipped
                continue
            for k in FIELDS:                              # empty text means null
                row[k] = row[k] if row[k] != "" else None
            row["total_amount"] = float(row["total_amount"]) if row["total_amount"] else None
            key[row["file"]] = row
    return key

def read_invoice(name):
    with open(os.path.join(INV_DIR, name), encoding="utf-8") as f:
        return f.read()
# print(len(load_key())) = 27

# Claude Extract node
def call_claude(text, model):
    body = {
        "model": model,
        "max_tokens": 4000,
        "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        "system": SYSTEM,
        "messages": [{"role": "user", "content": text}],
    }
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2026-10-21",
                 "content-type": "application/json"},
        json=body, timeout=30)
    if not r.ok:
        print(r.status_code, r.text)                      # Anthropic's message
    r.raise_for_status()
    res = r.json()
    block = next(b for b in res["content"] if b["type"] == "text")
    return json.loads(block["text"]), res["usage"]["input_tokens"], res["usage"]["output_tokens"]
#print(call_claude(read_invoice("invoice-01.txt"), "claude-haiku-5-5"))

# Validate note
ALLOWED = {"EUR", "USD", "VND"}

def judge(f):
    """Returns 'ok' or 'needs_review'. Any failed rule gives needs_review."""
    if any(f.get(k) in (None, "") for k in FIELDS):
        return "needs_review"
    try:
        if date.fromisoformat(f["invoice_date"]) > date.today():
            return "needs_review"
    except ValueError:
        return "needs_review"                       # not a real date
    if f["total_amount"] <= 0 or f["currency"] not in ALLOWED:
        return "needs_review"
    if not re.fullmatch(r"[A-Za-z0-9-]+", f["invoice_no"]):
        return "needs_review"
    return "ok"
#judge({"invoice_no":"A-1","supplier_name":"X","invoice_date":"2026-01-01","currency":"EUR","total_amount":10}) 

# the whole set
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00)}  # USD per million tokens, as in your Parse node

def evaluate(model):
    key = load_key()
    stats = {k: 0 for k in FIELDS + ["all", "status"]}
    mismatches, ms, tok_in, tok_out = [], [], 0, 0
    for name in sorted(key):
        t0 = time.time()
        try:
            f, ti, to = call_claude(read_invoice(name), model)
        except Exception as e:                           # a failed call counts as all wrong
            print("FAILED", name, e)
            f, ti, to = {k: None for k in FIELDS}, 0, 0
        ms.append((time.time() - t0) * 1000)
        tok_in += ti; tok_out += to
        if f.get("total_amount") is not None:
            f["total_amount"] = round(float(f["total_amount"]), 2)
        status = judge(f)
        k = key[name]
        ok = {x: (f.get(x) == k[x]) for x in FIELDS}
        for x in FIELDS:
            stats[x] += ok[x]
        stats["all"] += all(ok.values())
        stats["status"] += (status == k["expected_status"])
        if not all(ok.values()) or status != k["expected_status"]:
            mismatches.append((name, status, k["expected_status"], [x for x in FIELDS if not ok[x]]))
    n = len(key)
    print(f"\n{model}: {n} documents")
    for x in FIELDS + ["all", "status"]:
        print(f"  {x:14} {100 * stats[x] / n:5.1f}%")
    p = PRICES.get(model)
    cost = f"${(tok_in * p[0] + tok_out * p[1]) / 1e6:.6f}" if p else "n/a"
    print(f"  avg {sum(ms)/n:.0f} ms, slowest {max(ms):.0f} ms, tokens {tok_in} / {tok_out}, cost {cost}")
    print("  mismatches:", "none" if not mismatches else "")
    for name, st, ex, bad in mismatches:
        print(f"    {name}: status {st} (expected {ex}), wrong fields {bad}")

if __name__ == "__main__":
    evaluate(sys.argv[1] if len(sys.argv) > 1 else "claude-haiku-5-5")