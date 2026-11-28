"""Tests for the utterance splitter and item alias / sound-key helpers."""

import pytest

from app.parse.utterance import parse_utterance, is_done
from app.parse.aliases import alias_key, sound_key


# --- the demo line ---------------------------------------------------------
def test_demo_line_cement_damaged_ambiguous():
    u = parse_utterance("cement 98 bag, do phate hue")
    assert u.item_text == "cement"
    assert u.qty == 98
    assert u.unit == "bag"
    assert u.damaged == 2
    assert u.damage_ambiguous is True          # among-or-extra must be asked


def test_clean_line_saves_without_damage():
    u = parse_utterance("cement pachaas bori")
    assert u.item_text == "cement"
    assert u.qty == 50
    assert u.unit == "bag"
    assert u.damaged is None
    assert u.damage_ambiguous is False


def test_explicit_extra_signal_not_ambiguous():
    u = parse_utterance("cement 98 bag, 2 alag se phate")
    assert u.damaged == 2
    assert u.damage_ambiguous is False


def test_explicit_among_signal_not_ambiguous():
    u = parse_utterance("cement 98 bag, inme se 2 phate")
    assert u.damaged == 2
    assert u.damage_ambiguous is False


def test_unreadable_quantity_is_none():
    u = parse_utterance("cement kuch bori")
    assert u.qty is None                        # never invent a number


@pytest.mark.parametrize("phrase", ["ho gaya", "done", "khatam", "हो गया"])
def test_done_words(phrase):
    assert is_done(phrase)
    assert parse_utterance(phrase).is_done is True


# --- aliases ---------------------------------------------------------------
@pytest.mark.parametrize("variant,canon", [
    ("cement", "cement"),
    ("siment", "cement"),
    ("सीमेंट", "cement"),
    ("sariya", "steel_rod"),
    ("steel rod", "steel_rod"),
    ("eent", "bricks"),
    ("balu", "sand"),
])
def test_alias_variants_collapse(variant, canon):
    assert alias_key(variant) == canon


def test_unknown_alias_returns_none():
    assert alias_key("zzz unknown item") is None


# --- sound key near-twin detection ----------------------------------------
# Contract: alias_key gives spelling/script stability (tested above). sound_key
# exists ONLY to catch items that sound dangerously alike, so the matcher asks
# instead of auto-picking. We test that near-twins collide and clearly-different
# names do not.
def test_near_twins_collide_to_force_a_question():
    # fabricated near-twin pair to prove the collision mechanism fires
    assert sound_key("paint") == sound_key("pent")


def test_distinct_items_have_distinct_sound_keys():
    assert sound_key("cement") != sound_key("bricks")
    assert sound_key("sariya") != sound_key("balu")
