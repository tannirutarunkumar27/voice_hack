"""Tests for the matcher + ask-engine. The decisive behaviours:
  - a clean, cheap, matching line saves WITHOUT a question
  - every doubtful/costly case raises exactly the right question
  - a part shipment is a question, never filed as a shortage
"""

import pytest

from app.match import ChallanLine, match_utterance
from app.decide import decide, resolve
from app.parse.utterance import parse_utterance


def line(**kw):
    base = dict(line_id=1, item="cement", ordered_qty=50, challan_qty=50,
                unit="bag", unit_price=350.0, received=False)
    base.update(kw)
    return ChallanLine(**base)


def run(text, lines):
    u = parse_utterance(text)
    mr = match_utterance(u, lines)
    return u, mr, decide(u, mr)


def test_clean_line_saves_silently():
    u, mr, d = run("cement pachaas bori", [line()])
    assert not d.needs_question
    assert d.saved.counted_qty == 50
    assert d.saved.accepted_qty == 50
    assert d.saved.asked is False


def test_ambiguous_damage_asks_among_or_extra():
    u, mr, d = run("cement 98 bag, do phate hue", [line(ordered_qty=98, challan_qty=98)])
    assert d.needs_question
    assert d.question.kind == "among_or_extra"


def test_count_mismatch_asks():
    u, mr, d = run("cement pachpan bori", [line()])   # 55 vs challan 50
    assert d.needs_question
    assert d.question.kind == "confirm_count"


def test_part_shipment_is_a_question_not_a_shortage():
    # challan 30 of an order of 50: counted matches challan -> part-ship question
    u, mr, d = run("cement tees bori", [line(ordered_qty=50, challan_qty=30)])
    assert d.needs_question
    assert d.question.kind == "confirm_part_ship"


def test_high_value_line_confirmed_even_when_matching():
    # 50 * 1200 = 60000 >= 50000 threshold -> confirm even though count matches
    u, mr, d = run("cement pachaas bori", [line(unit_price=1200.0)])
    assert d.needs_question
    assert d.question.kind == "confirm_value"


def test_ordinary_bulk_line_saves_without_a_question():
    # 50 bags * 350 = 17500 < threshold, matches challan -> silent save
    u, mr, d = run("cement pachaas bori", [line(unit_price=350.0)])
    assert not d.needs_question
    assert d.saved.counted_qty == 50


def test_unknown_item_asks_which_item():
    u, mr, d = run("zzzz pachaas bori", [line()])
    assert d.needs_question
    assert d.question.kind == "which_item"


def test_unreadable_count_asks():
    u, mr, d = run("cement kuch bori", [line()])
    assert d.needs_question
    assert d.question.kind == "unreadable_count"


def test_resolve_builds_line_with_accepted_minus_damaged():
    rl = resolve(line(), counted=98, damaged=2, raw="cement 98 bag")
    assert rl.counted_qty == 98
    assert rl.damaged_qty == 2
    assert rl.accepted_qty == 96
    assert rl.asked is True
