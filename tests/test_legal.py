"""Tests for MSMED eligibility gating and the due-date invariant."""

from datetime import date

from app.legal import (
    Supplier, is_protected, working_due_date, clamp_due_date,
)


def small_mfr(**kw):
    base = dict(name="Acme Cement", category="small", activity="manufacturer",
                udyam_no="UDYAM-XX-00-0000000", reg_date=date(2021, 6, 1))
    base.update(kw)
    return Supplier(**base)


def test_eligible_small_manufacturer_is_protected():
    ok, reasons = is_protected(small_mfr())
    assert ok and reasons == []


def test_medium_supplier_not_protected():
    ok, _ = is_protected(small_mfr(category="medium"))
    assert not ok


def test_wholesale_trader_excluded():
    ok, reasons = is_protected(small_mfr(activity="trader_wholesale"))
    assert not ok
    assert any("trader" in r for r in reasons)


def test_missing_udyam_not_determined():
    r = working_due_date(small_mfr(udyam_no=None), delivery_date=date(2026, 12, 1))
    assert r.status == "not_determined"
    assert r.due_date is None


def test_no_agreement_uses_15_day_rule():
    r = working_due_date(small_mfr(), delivery_date=date(2026, 12, 1))
    assert r.status == "determined"
    assert r.due_date == date(2026, 12, 16)      # 1 Dec + 15 days


def test_agreed_date_within_cap_is_used():
    r = working_due_date(small_mfr(), delivery_date=date(2026, 12, 1),
                         agreed_due_date=date(2026, 12, 20))
    assert r.due_date == date(2026, 12, 20)


def test_agreed_date_beyond_cap_is_capped_at_45_days():
    r = working_due_date(small_mfr(), delivery_date=date(2026, 12, 1),
                         agreed_due_date=date(2027, 3, 1))
    # 1 Dec + 45 days = 15 Jan 2027
    assert r.due_date == date(2027, 1, 15)


def test_due_date_only_moves_earlier():
    """The core invariant: an objection recompute can never push the date out."""
    current = date(2026, 12, 16)
    # a later proposed date must be ignored
    assert clamp_due_date(current, date(2027, 1, 30)) == current
    # an earlier proposed date is accepted
    assert clamp_due_date(current, date(2026, 12, 10)) == date(2026, 12, 10)
