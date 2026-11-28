"""
Hindi / Hinglish / English spoken-number parser.

Converts a short spoken fragment into an integer count. Designed for the
receiving dock: quantities are small-to-medium whole numbers of bags, boxes,
pieces etc. We deliberately DO NOT try to cover every number 0-100 in words;
we cover bare digits, the common units/tens, and the compound words a
storekeeper actually says. Anything we are not sure about returns value=None
so the caller falls back to a typed/keypad entry instead of guessing.

Return contract: parse_number(text) -> ParsedNumber(value, confidence, span)
  value:      int or None  (None => could not confidently read a number)
  confidence: float 0..1   (1.0 = bare digits, 0.9 = known word, 0 = none)
  span:       (start, end) char offsets of the matched number, or None
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class ParsedNumber:
    value: Optional[int]
    confidence: float
    span: Optional[Tuple[int, int]]


# --- word tables -----------------------------------------------------------
# Roman (Hinglish) spellings first; Devanagari handled by a fold below.
# We keep spelling variants that real ASR engines emit.

_UNITS = {
    "zero": 0, "shunya": 0,
    "ek": 1, "one": 1,
    "do": 2, "two": 2,
    "teen": 3, "tin": 3, "three": 3,
    "char": 4, "chaar": 4, "four": 4,
    "panch": 5, "paanch": 5, "five": 5,
    "chah": 6, "chhah": 6, "che": 6, "six": 6,
    "saat": 7, "sat": 7, "seven": 7,
    "aath": 8, "ath": 8, "eight": 8,
    "nau": 9, "no": 9, "nine": 9,
    "das": 10, "dus": 10, "ten": 10,
}

# Tens and the common round/compound words a storekeeper uses out loud.
_TENS_AND_COMPOUNDS = {
    "gyarah": 11, "eleven": 11,
    "barah": 12, "baarah": 12, "twelve": 12,
    "pandrah": 15, "pandra": 15, "fifteen": 15,
    "bees": 20, "bis": 20, "twenty": 20,
    "pachees": 25, "pacchis": 25, "pachis": 25, "twentyfive": 25,
    "tees": 30, "tis": 30, "thirty": 30,
    "chalis": 40, "chaalis": 40, "forty": 40,
    "pachas": 50, "pachaas": 50, "pachhas": 50, "fifty": 50,
    "saath": 60, "sath": 60, "sixty": 60,  # note: collides w/ 'saat'(7); word list wins by exact key
    "sattar": 70, "seventy": 70,
    "assi": 80, "assee": 80, "eighty": 80,
    "nabbe": 90, "nabbey": 90, "ninety": 90,
    "sau": 100, "so": 100, "hundred": 100, "ek_sau": 100,
    # a few dense compounds that appear often on docks
    "pachpan": 55, "ikyawan": 51, "bavan": 52,
    "chausath": 64, "pachhattar": 75, "pchhattar": 75,
    "ninyanve": 99, "atthanve": 98,
}

# Devanagari digit fold -> ASCII digits
_DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

# A tiny set of Devanagari number words -> their Hinglish key
_DEV_WORDS = {
    "एक": "ek", "दो": "do", "तीन": "teen", "चार": "char", "पांच": "panch",
    "पाँच": "panch", "छह": "chah", "सात": "saat", "आठ": "aath", "नौ": "nau",
    "दस": "das", "बीस": "bees", "पचीस": "pachees", "तीस": "tees",
    "चालीस": "chalis", "पचास": "pachas", "साठ": "saath", "सत्तर": "sattar",
    "अस्सी": "assi", "नब्बे": "nabbe", "सौ": "sau",
}

_WORD_LOOKUP = {**_UNITS, **_TENS_AND_COMPOUNDS}

_DIGIT_RE = re.compile(r"\d+")


def _normalize(text: str) -> str:
    text = text.translate(_DEV_DIGITS)
    # replace devanagari number words with hinglish keys
    for dev, key in _DEV_WORDS.items():
        text = text.replace(dev, f" {key} ")
    return text.lower()


def parse_number(text: str) -> ParsedNumber:
    """Find the first confident number in `text`.

    Priority:
      1. Bare digits ("50", "०५")              -> confidence 1.0
      2. "ek sau" / "do sau" style (N*100)      -> confidence 0.85
      3. Single known word ("pachaas", "do")    -> confidence 0.9
    If nothing is recognised, value is None (caller must ask / accept typed).
    """
    if not text:
        return ParsedNumber(None, 0.0, None)

    norm = _normalize(text)

    # 1. bare digits win — most ASR emits digits for clear numbers
    m = _DIGIT_RE.search(norm)
    if m:
        try:
            return ParsedNumber(int(m.group()), 1.0, (m.start(), m.end()))
        except ValueError:
            pass

    tokens = re.findall(r"[a-z_]+", norm)

    # 2. "<unit> sau" => unit * 100  (ek sau = 100, do sau = 200)
    for i in range(len(tokens) - 1):
        if tokens[i] in _UNITS and tokens[i + 1] in ("sau", "so", "hundred"):
            return ParsedNumber(_UNITS[tokens[i]] * 100, 0.85, None)

    # 3. first standalone known word
    for tok in tokens:
        if tok in _WORD_LOOKUP:
            return ParsedNumber(_WORD_LOOKUP[tok], 0.9, None)

    return ParsedNumber(None, 0.0, None)
