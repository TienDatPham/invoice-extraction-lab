# Synthetic test data for the invoice pipeline

Everything here is invented: suppliers, addresses, invoice numbers, amounts and bank details are not real.

## Contents
- `invoices/invoice-01.txt` to `invoice-30.txt`: 30 plain-text invoices, English only.
- `answer-key.csv`: the correct values for each file, and what the pipeline should do with it.
- `generate_invoices.py`: the script that created both. See "Regenerating the files" below.

## Answer key columns
| Column | Meaning |
| --- | --- |
| `file` | the invoice file |
| `invoice_no`, `supplier_name`, `invoice_date`, `currency`, `total_amount` | the correct extraction. Empty means the value is not in the document. Dates are `YYYY-MM-DD`, currency is a 3-letter code, `total_amount` always has 2 decimals. |
| `expected_status` | the status the validation rules in `../REPORT.md` (section 4) should give: `ok` or `needs_review` |
| `expected_outcome` | `saved` (a row is written) or `duplicate_ignored` (identical text to an earlier file, so no second row) |
| `duplicate_of` | for duplicates, the earlier file with identical text |
| `expected_note` | the reason in plain words, for rows that are not `ok` (a suggestion, not a fixed text) |

## Composition
| Group | Files | Count |
| --- | --- | --- |
| Valid, `ok`, saved | 01 to 14, 24, 25, 29 | 17 |
| Missing a field | 15 (no invoice number), 16 (no date), 17 (no total), 30 (no supplier) | 4 |
| Future date (2030) | 18 | 1 |
| Total not above 0 (credit note) | 19 | 1 |
| Invalid invoice number characters | 20 | 1 |
| Currency not allowed, `needs_review` (JPY, CHF, GBP) | 21, 22, 23 | 3 |
| Exact duplicates of 02, 07, 11 | 26, 27, 28 | 3 |

## What makes some files hard
- Five layouts: a plain invoice, an invoice with subtotal and tax, an email, a short key-value list, and a noisy invoice with a due date, a purchase order number and bank details.
- Date styles: `2026-11-12`, `12 Nov 2026`, `12 November 2026`, `November 12, 2026`, `25/10/2026` (day above 12, so not ambiguous).
- Amount styles: `1,190.00 EUR`, `EUR 1,190.00`, `$1,500.00`, `€12,400.00`. VND and JPY amounts have no decimals.
- Subtotal, tax and due date appear next to the real total and invoice date. The key always uses the grand total and the invoice (issue) date.

## Regenerating the files
The script holds the data for all 30 invoices in one list (`DOCS`) and writes the files and the key from it, so they always match. It applies the validation rules from `../REPORT.md` (section 4) in the function `judge`, and the date rule uses `TODAY = date(2026, 11, 21)`.

```powershell
py -I generate_invoices.py .
```

- This **overwrites** everything in `invoices/` and `answer-key.csv`. Do not edit those files by hand; change `DOCS` or the rules in the script and run it again.
- Checked on 21 Nov 2026: running the script into an empty folder produced files identical to the ones here.
- It needs Python 3 (the `py` launcher on Windows) and nothing else to install.

## Notes and limits
- The key was generated from the same data as the files, so it matches them exactly. Author read files 17, 21 and 30 on 21 Nov 2026 and found the validation outcomes correct.
- Statuses follow the rules in `../REPORT.md` (section 4). If you change a rule, the key must change too.
- The future date is set in 2030 so the key stays valid for years.
- The duplicate files are byte-identical copies, so they have the same content hash.
