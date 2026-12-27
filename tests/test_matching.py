from decimal import Decimal

import pandas as pd
import pytest

from itcguard import matching as m
from make_sample_data import A, books, portal, row


def run(b, p, tol="1"):
    books_rows, e1 = m.load(pd.DataFrame(b, columns=m.COLUMNS), "books")
    portal_rows, e2 = m.load(pd.DataFrame(p, columns=m.COLUMNS), "2b")
    assert not e1 and not e2
    return m.reconcile(books_rows, portal_rows, Decimal(tol))


def only(b, p):
    results = run(b, p)
    assert len(results) == 1
    return results[0]


def inv(number="INV-1", taxable=1000, day="01-11-2026", **kw):
    return row(A, number, day, taxable, **kw)


def test_number_formats_match():
    assert only([inv("INV/001/26-27")], [inv("inv-1")])["category"] == m.MATCHED


def test_number_groups_stay_separate():
    assert m.normalise_invoice_no("A-1-23", "2026-27") != m.normalise_invoice_no("A-12-3", "2026-27")


def test_years_do_not_mix():
    cats = {r["category"] for r in run([inv(day="31-03-2026")], [inv(day="01-04-2026")])}
    assert m.MATCHED not in cats


def test_amount_mismatch_counts_only_excess():
    r = only([inv(taxable=1000)], [inv(taxable=500)])
    assert (r["category"], r["itc_at_risk"]) == (m.AMOUNT, Decimal("90.00"))


def test_portal_higher_is_not_at_risk():
    r = only([inv(taxable=500)], [inv(taxable=1000)])
    assert (r["itc_at_risk"], r["review_amount"]) == (0, Decimal("90.00"))


def test_tax_head():
    assert only([inv()], [inv(inter=True)])["category"] == m.HEAD


def test_rounding_tolerance():
    other = inv()
    other[6] = "91.00"
    assert only([inv()], [other])["category"] == m.MATCHED
    other[6] = "91.01"
    assert only([inv()], [other])["category"] == m.AMOUNT


def test_missing_both_ways():
    r = only([inv()], [])
    assert (r["category"], r["itc_at_risk"]) == (m.NOT_IN_2B, Decimal("180.00"))
    r = only([], [inv()])
    assert (r["category"], r["itc_at_risk"]) == (m.NOT_IN_BOOKS, 0)


def test_duplicate_counted_once():
    results = run([inv(), inv()], [inv()])
    assert sorted(r["category"] for r in results) == [m.DUPLICATE, m.MATCHED]
    assert m.totals(results)["at_risk"] == Decimal("180.00")


def test_possible_match():
    assert only([inv("ABC-1")], [inv("XYZ-9")])["category"] == m.POSSIBLE


def test_ambiguous_pair_is_not_guessed():
    cats = [r["category"] for r in run([inv("ABC-1")], [inv("X-1X"), inv("Y-2Y")])]
    assert m.POSSIBLE not in cats


def test_bad_rows_are_reported():
    bad_gstin, bad_date, negative = inv(), inv(day="31-02-2026"), inv()
    bad_gstin[0] = bad_gstin[0][:-1] + ("0" if bad_gstin[0][-1] != "0" else "1")
    negative[4] = "-5"
    rows, errors = m.load(pd.DataFrame([bad_gstin, bad_date, negative], columns=m.COLUMNS), "books")
    assert rows == [] and [e["line"] for e in errors] == [2, 3, 4]


def test_missing_column():
    with pytest.raises(ValueError, match="missing columns"):
        m.load(pd.DataFrame(columns=["invoice_no"]), "books")


def test_sample_data_by_hand():
    results = run(books, portal)
    # 002: 4500-450=4050, 003: 900 not in 2B, duplicate DOS-103: 270, TE-9002: 1170
    assert m.totals(results)["at_risk"] == Decimal("6390.00")
    assert {r["category"] for r in results} == {
        m.MATCHED, m.AMOUNT, m.HEAD, m.POSSIBLE, m.NOT_IN_2B, m.NOT_IN_BOOKS, m.DUPLICATE}


def test_csv_formula_is_neutralised():
    assert "'=1+1" in m.safe_csv(pd.DataFrame({"a": ["=1+1"]}))
