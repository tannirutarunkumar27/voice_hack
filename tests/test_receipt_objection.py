"""Tests for receipt summary + objection discipline."""

from datetime import date

from app.decide import ReceiptLine
from app.receipt import build_summary
from app.objection import build_objection


def rl(**kw):
    base = dict(line_id=1, item="cement", ordered_qty=50, challan_qty=50,
                counted_qty=50, damaged_qty=0, accepted_qty=50, unit="bag",
                asked=False, raw_transcript="")
    base.update(kw)
    # keep accepted consistent unless explicitly overridden
    if "accepted_qty" not in kw:
        base["accepted_qty"] = base["counted_qty"] - base["damaged_qty"]
    return ReceiptLine(**base)


def test_clean_receipt_has_no_discrepancies():
    s = build_summary([rl()])
    assert not s.has_discrepancies


def test_shortage_detected():
    s = build_summary([rl(counted_qty=45)])
    kinds = {d.kind for d in s.discrepancies}
    assert "shortage" in kinds


def test_part_shipment_is_not_a_shortage():
    s = build_summary([rl(ordered_qty=100, challan_qty=50, counted_qty=50)])
    kinds = {d.kind for d in s.discrepancies}
    assert "part_shipment" in kinds
    assert "shortage" not in kinds


def test_objection_only_from_discrepancies():
    clean = build_summary([rl()])
    draft = build_objection(clean, "Acme", "CH-1", date(2026, 12, 1), reason="x")
    assert draft.draftable is False     # nothing to object to


def test_objection_requires_reason():
    s = build_summary([rl(counted_qty=45)])
    draft = build_objection(s, "Acme", "CH-1", date(2026, 12, 1), reason="")
    assert draft.draftable is False


def test_objection_is_unsent_and_has_supplier_copy():
    s = build_summary([rl(counted_qty=45)])
    draft = build_objection(s, "Acme", "CH-1", date(2026, 12, 1),
                            reason="5 bags short on delivery")
    assert draft.draftable is True
    assert draft.sent is False
    assert "DRAFT" in draft.body_text
    assert draft.supplier_copy
    assert "extra days" not in draft.body_text.lower()   # never promise delay


def test_part_shipment_alone_does_not_make_an_objection():
    s = build_summary([rl(ordered_qty=100, challan_qty=50, counted_qty=50)])
    draft = build_objection(s, "Acme", "CH-1", date(2026, 12, 1), reason="x")
    assert draft.draftable is False
