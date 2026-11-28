"""Tests for the spoken-number parser. These are the load-bearing tests:
a wrong quantity that slips through silently is the worst failure mode."""

import pytest

from app.parse.numbers import parse_number


@pytest.mark.parametrize("text,expected", [
    # bare digits (what good ASR usually emits)
    ("50", 50),
    ("98 bag", 98),
    ("order of 125 pieces", 125),
    # devanagari digits
    ("०५", 5),
    ("४० bori", 40),
    # hinglish units
    ("ek", 1),
    ("do phate", 2),
    ("teen dabbe", 3),
    ("paanch", 5),
    ("das", 10),
    # hinglish tens / rounds
    ("bees", 20),
    ("pachees", 25),
    ("pachaas bori", 50),
    ("pachas bag", 50),
    ("chalis", 40),
    ("nabbe", 90),
    ("sau", 100),
    # dense compounds
    ("pachpan", 55),
    ("atthanve", 98),
    # <unit> sau
    ("do sau", 200),
    ("ek sau", 100),
    # devanagari words
    ("पचास", 50),
    ("दो", 2),
])
def test_known_numbers(text, expected):
    assert parse_number(text).value == expected


@pytest.mark.parametrize("text", [
    "",
    "cement bori",          # no number at all
    "kuch to hai",          # unknown words
    "phate hue",            # damage phrase, no count
])
def test_unknown_returns_none(text):
    """Unknown input must NOT guess — it returns None so we ask/type."""
    assert parse_number(text).value is None


def test_digits_have_full_confidence():
    assert parse_number("50").confidence == 1.0


def test_word_has_lower_confidence_than_digits():
    assert parse_number("pachaas").confidence < parse_number("50").confidence


def test_first_number_wins_in_mixed_fragment():
    # "cement pachaas bori" -> we only want the 50 here
    assert parse_number("cement pachaas bori").value == 50
