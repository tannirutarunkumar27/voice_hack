"""
Utterance splitter: turn one spoken line into a structured reading.

Example:
  "cement pachaas bori, do phate hue"
  -> Utterance(item_text="cement", qty=50, unit="bori",
               damaged=2, damage_phrase="phate hue", damage_ambiguous=True)

Key discipline from the plan:
  * If a damage count is present but it is unclear whether the damaged units are
    AMONG the counted quantity or EXTRA to it, set damage_ambiguous=True and do
    NOT try to resolve it. The ask-engine raises the question.
  * If the quantity cannot be read, qty is None -> caller must ask / accept typed
    input. We never invent a number.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from app.parse.numbers import parse_number

# words that mean "damaged" on a dock (hinglish + light devanagari)
_DAMAGE_WORDS = [
    "phata", "phati", "phate", "phata", "phate",
    "tuta", "tuti", "tute", "toota", "tooti",
    "kharab", "kharaab",
    "gila", "geela", "gili",
    "leak", "leakage",
    "dented", "dent",
    "टूटा", "टूटी", "फटा", "फटी", "खराब",
]
_DAMAGE_RE = re.compile("|".join(re.escape(w) for w in _DAMAGE_WORDS), re.IGNORECASE)

# unit words -> canonical unit
_UNITS = {
    "bori": "bag", "bora": "bag", "bag": "bag", "bags": "bag", "bori": "bag",
    "dabba": "box", "dabbe": "box", "box": "box", "boxes": "box", "carton": "box",
    "piece": "pc", "pieces": "pc", "pcs": "pc", "nag": "pc", "no": "pc",
    "kg": "kg", "kilo": "kg", "quintal": "quintal",
    "meter": "m", "metre": "m", "m": "m", "foot": "ft", "feet": "ft",
    "बोरी": "bag", "डिब्बा": "box", "पीस": "pc",
}

# phrases that signal the damaged units are EXTRA (not among the count)
_EXTRA_SIGNALS = ["alag", "extra", "upar se", "ke alawa", "अलग", "extraa"]
# phrases that signal damaged units are AMONG the count
_AMONG_SIGNALS = ["in me", "inme", "mein se", "me se", "isme", "among", "इनमें"]

# finish word
_DONE_WORDS = ["ho gaya", "hogaya", "done", "ho gya", "khatam", "हो गया"]


@dataclass
class Utterance:
    raw: str
    item_text: Optional[str] = None
    qty: Optional[int] = None
    qty_confidence: float = 0.0
    unit: Optional[str] = None
    damaged: Optional[int] = None
    damage_phrase: Optional[str] = None
    damage_ambiguous: bool = False
    is_done: bool = False
    notes: list[str] = field(default_factory=list)


def is_done(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in _DONE_WORDS)


def parse_utterance(text: str) -> Utterance:
    u = Utterance(raw=text)
    if not text or not text.strip():
        return u

    if is_done(text):
        u.is_done = True
        return u

    low = text.lower()

    # split into main count clause and a trailing damage clause on comma/aur/and
    parts = re.split(r",|\baur\b|\band\b|और", low, maxsplit=1)
    main = parts[0].strip()
    tail = parts[1].strip() if len(parts) > 1 else ""

    # --- main quantity ---
    pn = parse_number(main)
    u.qty = pn.value
    u.qty_confidence = pn.confidence

    # --- unit ---
    for token in re.findall(r"[a-zऀ-ॿ]+", main):
        if token in _UNITS:
            u.unit = _UNITS[token]
            break

    # --- item text: strip leading number words/digits + unit, keep the rest ---
    item = main
    if pn.span:
        item = (main[: pn.span[0]] + " " + main[pn.span[1]:]).strip()
    item_tokens = [
        t for t in re.findall(r"[a-zऀ-ॿ]+", item)
        if t not in _UNITS and parse_number(t).value is None
    ]
    u.item_text = " ".join(item_tokens).strip() or None

    # --- damage: look across the WHOLE utterance ---
    dm = _DAMAGE_RE.search(low)
    if dm:
        u.damage_phrase = _nearby_damage_phrase(low, dm.start())
        # damage count: prefer a number in the tail clause, else near the damage word
        dmg_source = tail if tail else low
        dpn = parse_number(dmg_source)
        u.damaged = dpn.value if dpn.value is not None else None

        # resolve among-vs-extra only if an explicit signal is present
        if any(s in low for s in _EXTRA_SIGNALS):
            u.damage_ambiguous = False
            u.notes.append("damage marked EXTRA")
        elif any(s in low for s in _AMONG_SIGNALS):
            u.damage_ambiguous = False
            u.notes.append("damage marked AMONG")
        elif u.damaged is not None and u.qty is not None:
            # count + damage both present, no signal => genuinely ambiguous
            u.damage_ambiguous = True
        else:
            u.damage_ambiguous = False

    return u


def _nearby_damage_phrase(text: str, idx: int) -> str:
    """Grab a small window around the damage word for display."""
    window = text[max(0, idx - 4): idx + 20]
    return window.strip()
