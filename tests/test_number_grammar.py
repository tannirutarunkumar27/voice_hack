"""The number grammar and the utterance rules that protect against silent
wrong quantities. Cases come from the researched Hindi number tables."""

from collections import defaultdict

import pytest

from app.parse import numbers as N
from app.parse.numbers import find_numbers, parse_number
from app.parse.utterance import parse_utterance


@pytest.mark.parametrize("text,want", [
    ("ek sau pachas", 150), ("do sau", 200), ("sau", 100), ("sau do", 102),
    ("dedh sau", 150), ("dhai sau", 250), ("sava sau", 125), ("paune sau", 75),
    ("sadhe teen sau", 350), ("paune do sau", 175),
    ("ek hazar paanch sau", 1500), ("do hazar", 2000), ("dhai hazar", 2500),
    ("ek lakh", 100000), ("1,500", 1500), ("98 bag", 98),
    ("twenty five", 25), ("one hundred fifty", 150),
    ("एक सौ पचास", 150), ("डेढ़ सौ", 150), ("साढ़े तीन सौ", 350), ("पाँच", 5), ("पांच", 5),
    ("ikkees", 21), ("pachees", 25), ("pachaas", 50), ("ninyanve", 99), ("atthanve", 98),
    ("paint das tin", 10),                       # 'tin' is a container, never a 3
])
def test_grammar(text, want):
    assert parse_number(text).value == want


@pytest.mark.parametrize("text", [
    "dedh",             # 1.5 is not a whole number: ask, do not round
    "sava do",          # 2.25
    "so", "no", "to",   # ordinary words are never numbers
    "chaaval", "",
])
def test_never_guess(text):
    assert parse_number(text).value is None


def test_every_hindi_number_0_to_99_is_covered():
    seen = {}
    for line in N._TABLE.strip().splitlines():
        n, dev, rom = (p.strip() for p in line.split("|"))
        seen[int(n)] = (dev.split(), rom.split())
    assert sorted(seen) == list(range(100))
    for n, (dev, rom) in seen.items():
        for w in dev:
            assert parse_number(w).value == n, (n, w)
        for w in rom:
            assert parse_number(w).value == n, (n, w)


def test_no_spelling_variant_is_shared_by_two_different_numbers():
    roman, dev = defaultdict(set), defaultdict(set)
    for line in N._TABLE.strip().splitlines():
        n, d, r = (p.strip() for p in line.split("|"))
        for w in r.split():
            roman[N._skeleton(w)].add(int(n))
        for w in d.split():
            dev[N._dev_norm(w)].add(int(n))
    assert {k: v for k, v in roman.items() if len(v) > 1} == {}
    assert {k: v for k, v in dev.items() if len(v) > 1} == {}


def test_two_adjacent_numbers_are_separate_runs():
    assert [r.value for r in find_numbers("98 2")] == [98, 2]
    assert [r.value for r in find_numbers("cement 98 bag do phate")] == [98, 2]


# --- utterances ------------------------------------------------------------
def test_damage_count_is_the_number_nearest_the_damage_word():
    u = parse_utterance("cement 98 bag do phate hue")            # no comma
    assert (u.item_text, u.qty, u.damaged, u.unit) == ("cement", 98, 2, "bag")
    assert u.damage_ambiguous is True


def test_damage_first_then_count():
    u = parse_utterance("do phate hue cement 98 bag")
    assert (u.qty, u.damaged) == (98, 2)


def test_damage_word_without_a_count_is_not_zero_damage():
    u = parse_utterance("steel 40 piece phate hue")
    assert u.qty == 40 and u.damaged is None and u.damage_count_missing


def test_explicit_signals_remove_the_among_extra_question():
    among = parse_utterance("cement 98 bag inme se 3 phate")
    assert among.damage_ambiguous is False and (among.qty, among.damaged) == (98, 3)


def test_extra_damaged_units_are_added_to_the_count():
    """'98 bag, 2 alag se phate': 98 good + 2 damaged extras = 100 arrived."""
    extra = parse_utterance("cement 98 bag 2 alag se phate")
    assert extra.damage_ambiguous is False and (extra.qty, extra.damaged) == (100, 2)


def test_sau_do_phate_keeps_both_readings():
    u = parse_utterance("cement sau do phate")
    assert {(r.qty, r.damaged) for r in u.readings} == {(100, 2), (102, None)}


def test_disagreeing_alternatives_are_kept():
    u = parse_utterance("steel 40 piece", ["steel 40 piece", "steel 14 piece"])
    assert {r.qty for r in u.readings} == {40, 14}


def test_agreeing_alternatives_add_no_noise():
    u = parse_utterance("steel 40 piece", ["steel 40 piece", "steel forty piece", "steal 40 piece"])
    assert len(u.readings) == 1


def test_filler_words_do_not_leak_into_the_item():
    assert parse_utterance("cement pachaas bori mila hai").item_text == "cement"
