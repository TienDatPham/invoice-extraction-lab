"""Generate 30 synthetic invoice text files plus an answer key.

All suppliers, addresses, numbers and bank details are invented.
Run from this folder:  py -I generate_invoices.py .
"""
import csv
import os
import re
import sys
from datetime import date, timedelta
from decimal import Decimal

OUT = sys.argv[1]
INV_DIR = os.path.join(OUT, "invoices")
os.makedirs(INV_DIR, exist_ok=True)

TODAY = date(2026, 11, 21)
ALLOWED = {"EUR", "USD", "VND"}
SYM = {"EUR": "€", "USD": "$", "GBP": "£"}
ZERO_DEC = {"VND", "JPY"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def D(s):
    return Decimal(s)


# (id, layout, invoice_no, supplier, iso_date, total, currency, date_style, amount_style, dup_of)
DOCS = [
    (1, "A", "4711", "Brightwater Supplies Ltd", "2026-11-12", D("1190.00"), "EUR", "dmy", "after", None),
    (2, "A", "INV-2026-0042", "Kestrel Office Goods", "2026-10-05", D("89.90"), "USD", "iso", "after", None),
    (3, "B", "10023", "Lumen Print Works", "2026-09-18", D("2450.75"), "EUR", "long", "after", None),
    (4, "B", "A-7781", "Harbor & Pine Catering", "2026-08-30", D("310.50"), "USD", "mdy", "before", None),
    (5, "C", "5530", "Orchid Valley Logistics", "2026-10-25", D("7200.00"), "EUR", "slash", "after", None),
    (6, "C", "INV-0099", "Quartz Software Services", "2026-07-14", D("1500.00"), "USD", "long", "symbol", None),
    (7, "D", "2026-117", "Maple Row Stationery", "2026-06-03", D("64.20"), "EUR", "iso", "after", None),
    (8, "D", "88-12", "Tidewell Cleaning Co.", "2026-05-19", D("4500000"), "VND", "dmy", "after", None),
    (9, "E", "30415", "Fernhill Garden Centre", "2026-11-02", D("985.00"), "USD", "mdy", "after", None),
    (10, "E", "FH-2208", "Copperleaf Studio", "2026-04-27", D("12400.00"), "EUR", "long", "symbol", None),
    (11, "A", "3302", "Ironbridge Tools Ltd", "2026-03-09", D("275.00"), "EUR", "iso", "symbol", None),
    (12, "B", "INV-5-2026", "Saffron Lane Bakery", "2026-02-23", D("42.60"), "EUR", "dmy", "after", None),
    (13, "C", "7410", "Bluepeak Consulting", "2026-01-30", D("18900.00"), "USD", "mdy", "before", None),
    (14, "E", "RW-0613", "Redwood Freight", "2026-09-07", D("23500000"), "VND", "long", "after", None),
    # invalid documents
    (15, "A", None, "Stonegate Printing", "2026-10-12", D("560.00"), "EUR", "dmy", "after", None),
    (16, "D", "9921", "Pinecrest Hardware", None, D("130.00"), "EUR", "iso", "after", None),
    (17, "D", "6120", "Marigold Events", "2026-08-08", None, "EUR", "iso", "after", None),
    (18, "A", "4890", "Brightwater Supplies Ltd", "2030-01-15", D("330.00"), "USD", "iso", "after", None),
    (19, "A", "CN-0071", "Kestrel Office Goods", "2026-10-20", D("-250.00"), "EUR", "dmy", "after", None),
    (20, "B", "INV#4711/A", "Lumen Print Works", "2026-09-02", D("780.00"), "EUR", "long", "after", None),
    (21, "A", "3150", "Sakura Trading Co.", "2026-10-01", D("150000"), "JPY", "iso", "after", None),
    (22, "B", "CH-2231", "Alpenrose Chocolates", "2026-08-14", D("640.00"), "CHF", "dmy", "after", None),
    (23, "E", "UK-5518", "Thistledown Books", "2026-07-30", D("99.00"), "GBP", "mdy", "symbol", None),
    # more valid documents
    (24, "D", "T-1004", "Quartz Software Services", "2026-11-15", D("1200.00"), "USD", "iso", "after", None),
    (25, "B", "INV-2026-0107", "Copperleaf Studio", "2026-11-18", D("3300.00"), "EUR", "iso", "after", None),
    # exact duplicates of earlier files
    (26, None, None, None, None, None, None, None, None, 2),
    (27, None, None, None, None, None, None, None, None, 7),
    (28, None, None, None, None, None, None, None, None, 11),
    (29, "E", "A9-44", "Saffron Lane Bakery", "2026-10-31", D("1875.50"), "USD", "slash", "after", None),
    (30, "C", "8802", None, "2026-09-22", D("410.00"), "USD", "long", "after", None),
]


def fmt_date(iso, style, check=False):
    y, m, d = (int(x) for x in iso.split("-"))
    if style == "iso":
        return iso
    if style == "dmy":
        return f"{d} {MONTHS[m - 1][:3]} {y}"
    if style == "long":
        return f"{d} {MONTHS[m - 1]} {y}"
    if style == "mdy":
        return f"{MONTHS[m - 1]} {d}, {y}"
    if style == "slash":
        if check:
            assert d > 12, "slash dates must be unambiguous (day > 12)"
        return f"{d:02d}/{m:02d}/{y}"
    raise ValueError(style)


def fmt_num(total, cur):
    if cur in ZERO_DEC:
        return f"{int(total):,}"
    return f"{total:,.2f}"


def fmt_amount(total, cur, style):
    num = fmt_num(total, cur)
    if style == "symbol" and cur in SYM:
        return f"{SYM[cur]}{num}"
    if style == "before":
        return f"{cur} {num}"
    return f"{num} {cur}"


def net_tax(total, cur):
    q = Decimal("1") if cur in ZERO_DEC else Decimal("0.01")
    net = (total / Decimal("1.10")).quantize(q)
    return net, total - net


def render(doc):
    n, layout, no, sup, iso, total, cur, dstyle, astyle, _ = doc
    addr = f"Sample Road {n + 10}, Sampletown"
    fd = fmt_date(iso, dstyle, check=True) if iso else None
    amt = fmt_amount(total, cur, astyle) if total is not None else None
    L = []
    if layout == "A":
        head = "INVOICE"
        if no:
            head = ("CREDIT NOTE No. " if no.startswith("CN") else "INVOICE No. ") + no
        L.append(head)
        if sup:
            L.append(sup)
        L.append(addr)
        if fd:
            L.append(f"Date: {fd}")
        if amt:
            L.append(f"Total due: {amt}")
    elif layout == "B":
        if sup:
            L.append(sup)
        L += [addr, ""]
        if no:
            L.append(f"Invoice number: {no}")
        if fd:
            L.append(f"Invoice date: {fd}")
        L += ["Payment terms: 30 days", "", "Description: Services rendered"]
        if amt:
            net, tax = net_tax(total, cur)
            L += [f"Subtotal: {fmt_amount(net, cur, 'after')}",
                  f"Tax (10%): {fmt_amount(tax, cur, 'after')}",
                  f"Total: {amt}"]
    elif layout == "C":
        subject = "Subject: Invoice"
        if no:
            subject += f" {no}"
        if sup:
            subject += f" from {sup}"
        body = "Please find our invoice"
        if no:
            body += f" {no}"
        if amt:
            body += f" for {amt}"
        if fd:
            body += f", issued on {fd}"
        body += "."
        L = [subject, "", "Hello,", "", body, "Payment is due within 30 days.", "",
             "Kind regards,", sup or "Accounts team"]
    elif layout == "D":
        if sup:
            L.append(f"Supplier: {sup}")
        if no:
            L.append(f"Ref: {no}")
        if fd:
            L.append(f"Issued: {fd}")
        if total is not None:
            L.append(f"Amount: {fmt_num(total, cur)}")
        if cur:
            L.append(f"Currency: {cur}")
    elif layout == "E":
        L = [f"{sup} - Accounts Receivable" if sup else "Accounts Receivable", addr, "",
             "BILL TO: Sample Customer Ltd, Example Road 1, Sampletown", ""]
        if no:
            L.append(f"Invoice # {no}")
        if fd:
            due = date.fromisoformat(iso) + timedelta(days=30)
            L += [f"Invoice date: {fd}", f"Due date: {fmt_date(due.isoformat(), dstyle)}"]
        L.append(f"Purchase order: PO-{1000 + n}")
        if amt:
            net, tax = net_tax(total, cur)
            L += ["", f"Subtotal: {fmt_amount(net, cur, 'after')}",
                  f"Tax: {fmt_amount(tax, cur, 'after')}",
                  f"Amount due: {amt}"]
        L += ["", "Bank: Sample Bank, IBAN XX00 TEST 0000 0000"]
    else:
        raise ValueError(layout)
    return "\n".join(L) + "\n"


def judge(no, sup, iso, total, cur):
    """Apply the validation rules. Returns (status, note)."""
    fails = []
    missing = [name for name, v in (("invoice_no", no), ("supplier_name", sup),
                                    ("invoice_date", iso), ("currency", cur),
                                    ("total_amount", total)) if v in (None, "")]
    if missing:
        fails.append(("needs_review", "missing " + ", ".join(missing)))
    if iso and date.fromisoformat(iso) > TODAY:
        fails.append(("needs_review", "future date"))
    if total is not None and total <= 0:
        fails.append(("needs_review", "total not above 0"))
    if cur and cur not in ALLOWED:
        fails.append(("needs_review", "currency not allowed"))
    if no and not re.fullmatch(r"[A-Za-z0-9-]+", no):
        fails.append(("needs_review", "invalid invoice_no characters"))
    assert len(fails) <= 1, (no, fails)
    return fails[0] if fails else ("ok", "")


by_id = {d[0]: d for d in DOCS}
texts = {}
rows = []
for doc in DOCS:
    n, dup = doc[0], doc[9]
    src = by_id[dup] if dup else doc
    text = texts[src[0]] if dup else render(doc)
    texts[n] = text
    _, _, no, sup, iso, total, cur, _, _, _ = src
    status, note = judge(no, sup, iso, total, cur)
    fname = f"invoice-{n:02d}.txt"
    with open(os.path.join(INV_DIR, fname), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    rows.append({
        "file": fname,
        "invoice_no": no or "",
        "supplier_name": sup or "",
        "invoice_date": iso or "",
        "currency": cur or "",
        "total_amount": "" if total is None else f"{total:.2f}",
        "expected_status": status,
        "expected_outcome": "duplicate_ignored" if dup else "saved",
        "duplicate_of": f"invoice-{dup:02d}.txt" if dup else "",
        "expected_note": note,
    })

with open(os.path.join(OUT, "answer-key.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

counts = {}
for r in rows:
    k = (r["expected_status"], r["expected_outcome"])
    counts[k] = counts.get(k, 0) + 1
print(len(rows), "files written")
for k, v in sorted(counts.items()):
    print(k, v)
