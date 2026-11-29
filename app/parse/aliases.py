"""
Item aliases + a cross-script sound key.

Two jobs:
  1. alias_key(name): collapse spelling/script variants of the SAME item to a
     canonical token, so "cement"/"siment"/"सीमेंट" all map together.
  2. sound_key(name): a crude soundex-style fold used ONLY to detect when two
     *different* open lines sound dangerously alike (near-twins). Short names
     are unreliable under sound folding (per IndicSoundex), so the matcher
     treats a sound-key collision as a reason to ASK, never to auto-pick.
"""

from __future__ import annotations

import re

# Canonical item -> spoken variants we expect from ASR (hinglish + devanagari).
# This is demo-seed scope; real deployments load it per supplier catalogue.
ALIASES: dict[str, list[str]] = {
    "cement": ["cement", "siment", "सीमेंट", "sment"],
    "steel_rod": ["steel", "sariya", "saria", "sariyaa", "rod", "सरिया", "steel rod"],
    "bricks": ["bricks", "brick", "eent", "int", "ईंट", "इट"],
    "sand": ["sand", "ret", "reti", "बालू", "balu"],
    "paint": ["paint", "पेंट", "pent"],
    "tiles": ["tiles", "tile", "tails", "टाइल्स"],
    "pipe": ["pipe", "paip", "पाइप"],
    "wire": ["wire", "taar", "तार"],
    # a kirana's stock
    "atta": ["atta", "ata", "aata", "आटा", "flour"],
    "oil": ["oil", "tel", "तेल", "sunflower", "refined"],
    "biscuits": ["biscuit", "biscuits", "बिस्किट", "biskut"],
    "soap": ["soap", "sabun", "साबुन"],
    "sugar": ["sugar", "cheeni", "chini", "चीनी", "shakkar"],
    "rice": ["rice", "chawal", "चावल"],
    "dal": ["dal", "daal", "दाल"],
    "salt": ["salt", "namak", "नमक"],
    "tea": ["tea", "chai", "चाय", "chaipatti"],
}

# The shop a delivery belongs to decides how the screen is painted (kirana, hardware,
# building materials). An item that is not listed here simply does not vote.
TRADES = ("kirana", "hardware", "building", "general")
TRADE_OF_ITEM = {
    "atta": "kirana", "oil": "kirana", "biscuits": "kirana", "soap": "kirana", "sugar": "kirana",
    "rice": "kirana", "dal": "kirana", "salt": "kirana", "tea": "kirana",
    "pipe": "hardware", "wire": "hardware", "paint": "hardware", "tiles": "hardware",
    "cement": "building", "steel_rod": "building", "bricks": "building", "sand": "building",
}


def derive_trade(items) -> str:
    """The shop type for a list of item codes: the trade most of them belong to.
    A tie goes to the trade that appears first. No known item means 'general'."""
    votes: dict[str, int] = {}
    for code in items:
        trade = TRADE_OF_ITEM.get(code)
        if trade:
            votes[trade] = votes.get(trade, 0) + 1
    return max(votes, key=votes.get) if votes else "general"


_DEV_TO_ROMAN = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "च": "ch", "छ": "chh",
    "ज": "j", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p",
    "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r",
    "ल": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h",
    "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e",
    "ै": "ai", "ो": "o", "ौ": "au", "ं": "n", "ँ": "n", "्": "",
    "ई": "i", "आ": "a", "ए": "e", "ओ": "o", "उ": "u", "इ": "i", "अ": "a",
}

# build reverse index: variant(normalised) -> canonical
_VARIANT_INDEX: dict[str, str] = {}


def _romanize(text: str) -> str:
    out = []
    for ch in text:
        out.append(_DEV_TO_ROMAN.get(ch, ch))
    return "".join(out)


def _normalize(text: str) -> str:
    text = _romanize(text.strip().lower())
    return re.sub(r"[^a-z0-9]", "", text)


for _canon, _variants in ALIASES.items():
    for _v in _variants:
        _VARIANT_INDEX[_normalize(_v)] = _canon
    _VARIANT_INDEX.setdefault(_normalize(_canon), _canon)


def normalize(text: str) -> str:
    """Public normaliser: romanise Devanagari, lowercase, keep a-z0-9 only."""
    return _normalize(text)


def alias_key(name: str, extra: dict | None = None):
    """Return the canonical item token for `name`, or None if unknown.

    `extra` maps normalised alias -> canonical item (aliases learned from
    storekeepers or loaded from the database). It is checked first so a
    shop's own word wins over the built-in list.
    """
    norm = _normalize(name)
    if extra and norm in extra:
        return extra[norm]
    return _VARIANT_INDEX.get(norm)


# --- sound key -------------------------------------------------------------
# Fold phonetically-close consonants into the same class. Deliberately simple.
_SOUND_CLASSES = {
    "b": "1", "p": "1", "f": "1", "v": "1",
    "s": "2", "z": "2", "sh": "2",  # 'sh' handled as two chars -> both '2'
    "t": "3", "d": "3", "th": "3", "dh": "3",
    "k": "4", "g": "4", "kh": "4", "gh": "4", "c": "4", "q": "4", "x": "4",
    "m": "5", "n": "5",
    "r": "6", "l": "6",
    "j": "7", "ch": "7",
    "y": "8", "h": "8", "w": "8",
}


def sound_key(name: str) -> str:
    """A short phonetic signature. Drops vowels, folds consonant classes,
    squeezes repeats. Used to flag near-twins, not to identify items."""
    norm = _normalize(name)
    sig = []
    for ch in norm:
        if ch.isdigit():
            continue  # ignore digits inside names
        cls = _SOUND_CLASSES.get(ch)
        if cls is None:
            continue  # vowels / unknown dropped
        if not sig or sig[-1] != cls:
            sig.append(cls)
    return "".join(sig)[:4]
