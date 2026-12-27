"""Reconciliation of a purchase register against GSTR-2B. No AI in this file."""
import hashlib
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

import pandas as pd

AMOUNTS = ["taxable_value", "igst", "cgst", "sgst"]
COLUMNS = ["supplier_gstin", "supplier_name", "invoice_no", "invoice_date"] + AMOUNTS
GSTIN_RE = re.compile(r"\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]")
CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

MATCHED = "Matched"
AMOUNT = "Amount mismatch"
HEAD = "Tax head mismatch"
POSSIBLE = "Possible match"
NOT_IN_2B = "Missing in 2B"
NOT_IN_BOOKS = "Missing in books"
DUPLICATE = "Duplicate"
ZERO = Decimal("0")


def gstin_check_char(first14):
    total = 0
    for i, ch in enumerate(first14):
        product = CHARS.index(ch) * (1 if i % 2 == 0 else 2)
        total += product // 36 + product % 36
    return CHARS[(36 - total % 36) % 36]


def valid_gstin(gstin):
    return bool(GSTIN_RE.fullmatch(gstin)) and gstin[-1] == gstin_check_char(gstin[:14])


def parse_date(text):
    for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError("date must be DD-MM-YYYY, DD/MM/YYYY or YYYY-MM-DD")


def financial_year(d: date):
    start = d.year if d.month >= 4 else d.year - 1
    return f"{start}-{(start + 1) % 100:02d}"


def normalise_invoice_no(number, fy):
    """INV/001/26-27 and inv-1 give the same key. Number groups stay separate."""
    text = number.upper()
    start, end = fy.split("-")  # "2026", "27"
    # remove the year label (26-27, 2026-27 or 2026-2027) for this financial year only
    year_label = rf"(?<!\d)(?:{start}|{start[2:]})[-/](?:20)?{end}(?!\d)"
    text = re.sub(year_label, " ", text)
    parts = re.findall(r"[A-Z]+|\d+", text)
    return "-".join(p.lstrip("0") or "0" if p.isdigit() else p for p in parts)


def parse_amount(text):
    try:
        value = Decimal(text.replace(",", "") or "0")
    except InvalidOperation:
        raise ValueError(f"'{text}' is not a number")
    if not value.is_finite() or value < 0:
        raise ValueError("amounts must be zero or more (credit notes are not supported)")
    return value.quantize(Decimal("0.01"))


def load(df, source):
    """Return (good rows, list of problems). Bad rows are reported, never guessed."""
    df = df.rename(columns=lambda c: str(c).strip().lower())
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{source}: missing columns: {', '.join(missing)}")
    rows, errors = [], []
    for line, raw in enumerate(df[COLUMNS].fillna("").astype(str).to_dict("records"), start=2):
        row = {k: v.strip() for k, v in raw.items()}
        try:
            row["supplier_gstin"] = row["supplier_gstin"].upper()
            if not valid_gstin(row["supplier_gstin"]):
                raise ValueError("invalid GSTIN")
            day = parse_date(row["invoice_date"])
            row["invoice_date"] = day.isoformat()
            row["fy"] = financial_year(day)
            row["key"] = normalise_invoice_no(row["invoice_no"], row["fy"])
            if not row["key"]:
                raise ValueError("invoice number is empty")
            for col in AMOUNTS:
                row[col] = parse_amount(row[col])
            if row["igst"] and (row["cgst"] or row["sgst"]):
                raise ValueError("has both IGST and CGST/SGST")
            row["gst"] = row["igst"] + row["cgst"] + row["sgst"]
            row["line"] = line
            rows.append(row)
        except ValueError as exc:
            errors.append({"file": source, "line": line, "invoice_no": row["invoice_no"], "problem": str(exc)})
    return rows, errors


def _result(category, book, portal, reason, at_risk=ZERO, review=ZERO):
    row = book or portal
    identity = "|".join(
        str(x) for r in (book, portal) for x in ((r["line"], r["supplier_gstin"], r["key"], r["gst"]) if r else ("-",))
    )
    return {
        "id": hashlib.sha256(f"{category}|{identity}".encode()).hexdigest()[:12],
        "category": category,
        "supplier_gstin": row["supplier_gstin"],
        "supplier_name": row["supplier_name"],
        "invoice_no": row["invoice_no"],
        "books": book,
        "portal": portal,
        "books_gst": book["gst"] if book else None,
        "portal_gst": portal["gst"] if portal else None,
        "itc_at_risk": at_risk,
        "review_amount": review,
        "reason": reason,
    }


def _compare(book, portal, tol):
    if abs(book["gst"] - portal["gst"]) > tol:
        excess = max(book["gst"] - portal["gst"], ZERO)
        if excess:
            return _result(AMOUNT, book, portal, "Books claim more GST than GSTR-2B shows", at_risk=excess)
        return _result(AMOUNT, book, portal, "GSTR-2B shows more GST than books", review=portal["gst"] - book["gst"])
    if any(abs(book[c] - portal[c]) > tol for c in ("igst", "cgst", "sgst")):
        return _result(HEAD, book, portal, "Same total GST, different IGST/CGST/SGST split", review=book["gst"])
    if abs(book["taxable_value"] - portal["taxable_value"]) > tol:
        return _result(AMOUNT, book, portal, "GST agrees but taxable value differs", review=book["gst"])
    note = "" if book["invoice_date"] == portal["invoice_date"] else "Matched; invoice dates differ"
    return _result(MATCHED, book, portal, note or "Invoice and amounts agree")


def _looks_same(book, portal, tol):
    close = (
        abs(book["gst"] - portal["gst"]) <= tol
        and abs(book["taxable_value"] - portal["taxable_value"]) <= tol
    )
    days = abs((date.fromisoformat(book["invoice_date"]) - date.fromisoformat(portal["invoice_date"])).days)
    if not close or book["fy"] != portal["fy"]:
        return None
    if book["supplier_gstin"] == portal["supplier_gstin"] and days <= 7:
        return "Same supplier, amounts and nearby date, but invoice numbers differ"
    if book["key"] == portal["key"] and days == 0:
        return "Same invoice number, date and amounts, but GSTIN differs"
    return None


def reconcile(books, portal, tol=Decimal("1")):
    def group(rows):
        groups = {}
        for r in rows:
            groups.setdefault((r["supplier_gstin"], r["fy"], r["key"]), []).append(r)
        return groups

    b_groups, p_groups = group(books), group(portal)
    results, lone_books, lone_portal = [], [], []
    for key in dict.fromkeys([*b_groups, *p_groups]):
        b, p = list(b_groups.get(key, [])), list(p_groups.get(key, []))
        if b and p:
            # pair the closest amounts first so the true original is matched
            book, other = min(((x, y) for x in b for y in p), key=lambda t: abs(t[0]["gst"] - t[1]["gst"]))
            results.append(_compare(book, other, tol))
            b.remove(book)
            p.remove(other)
            results += [_result(DUPLICATE, x, None, "Entered more than once in books", at_risk=x["gst"]) for x in b]
            results += [_result(DUPLICATE, None, x, "Reported more than once in GSTR-2B", review=x["gst"]) for x in p]
        elif b:
            lone_books.append(b[0])
            results += [_result(DUPLICATE, x, None, "Entered more than once in books", at_risk=x["gst"]) for x in b[1:]]
        else:
            lone_portal.append(p[0])
            results += [_result(DUPLICATE, None, x, "Reported more than once in GSTR-2B", review=x["gst"]) for x in p[1:]]

    # Suggest a pair only when each side has exactly one candidate.
    used = set()
    for book in lone_books:
        found = [p for p in lone_portal if _looks_same(book, p, tol)]
        if len(found) == 1 and sum(bool(_looks_same(x, found[0], tol)) for x in lone_books) == 1:
            results.append(_result(POSSIBLE, book, found[0], _looks_same(book, found[0], tol), review=book["gst"]))
            used.update([id(book), id(found[0])])
    results += [_result(NOT_IN_2B, b, None, "Supplier invoice is not in GSTR-2B", at_risk=b["gst"])
                for b in lone_books if id(b) not in used]
    results += [_result(NOT_IN_BOOKS, None, p, "In GSTR-2B but not in the purchase register", review=p["gst"])
                for p in lone_portal if id(p) not in used]
    return sorted(results, key=lambda r: (-r["itc_at_risk"], -r["review_amount"], r["invoice_no"]))


def totals(results):
    return {
        "invoices": len(results),
        "exceptions": sum(r["category"] != MATCHED for r in results),
        "at_risk": sum((r["itc_at_risk"] for r in results), ZERO),
        "review": sum((r["review_amount"] for r in results), ZERO),
    }


def to_frame(results):
    cols = ["category", "supplier_name", "supplier_gstin", "invoice_no", "books_gst",
            "portal_gst", "itc_at_risk", "review_amount", "reason"]
    return pd.DataFrame([{c: r[c] for c in cols} for r in results], columns=cols)


def safe_csv(frame):
    """Stop spreadsheet programs from running text cells as formulas."""
    def clean(v):
        return "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@", "\t", "\r")) else v
    return frame.apply(lambda col: col.map(clean)).to_csv(index=False)
