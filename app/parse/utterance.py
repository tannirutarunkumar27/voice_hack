"""
Utterance splitter: turn one spoken line into a structured reading.

Example:
  "cement pachaas bori do phate hue"
  -> item_text="cement", qty=50, unit="bag", damaged=2, damage_ambiguous=True

Design rules (each one is a place a wrong value could otherwise slip through):

  * Speech engines do not emit commas, so nothing here relies on punctuation.
    The damage count is the number nearest the damage word, not "the first
    number after a comma".
  * If a damage word appears but no damage count, `damaged` stays None and the
    ask-engine asks "how many?" - we never save "0 damaged" for them.
  * If damage and count are both present but nothing says whether the damaged
    units are AMONG the counted ones or EXTRA, damage_ambiguous=True.
  * If the same words could be read two ways ("sau do phate" = 102, or 100 with
    2 damaged), or the speech engine's alternatives disagree on the numbers,
    every distinct reading is kept in `readings` and the ask-engine asks.
  * Unreadable numbers are None, never guessed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from app.parse.numbers import NumberRun, find_numbers, tokenize, _skeleton, _dev_norm

# --- damage words (skeleton-matched for Roman, normalised for Devanagari) ---
_DAMAGE_ROMAN = [
    "phata", "phati", "phate", "phat", "phatta", "phatha", "fata", "fati", "fate",
    "tuta", "tuti", "tute", "toota", "tooti", "toot", "tut",
    "kharab", "kharaab", "kharabi",
    "gila", "geela", "gili", "gile", "geeli",
    "leak", "leakage", "leaking", "leaked",
    "dent", "dented", "damage", "damaged", "broken", "torn", "wet",
    "kata", "katta", "kati",
]
_DAMAGE_DEV = ["टूटा", "टूटी", "टूटे", "फटा", "फटी", "फटे", "खराब", "गीला", "गीली",
               "लीक", "कटा", "कटी", "डैमेज"]
_DAMAGE_SK = {_skeleton(w) for w in _DAMAGE_ROMAN}
_DAMAGE_DN = {_dev_norm(w) for w in _DAMAGE_DEV}

# unit words -> canonical unit
_UNITS = {
    "bori": "bag", "bora": "bag", "bag": "bag", "bags": "bag", "sack": "bag",
    "dabba": "box", "dabbe": "box", "box": "box", "boxes": "box",
    "carton": "box", "cartons": "box", "peti": "box",
    "piece": "pc", "pieces": "pc", "pcs": "pc", "pc": "pc", "nag": "pc", "nos": "pc",
    "each": "pc", "unit": "pc", "units": "pc",
    "kg": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg",
    "quintal": "quintal", "ton": "ton", "tonne": "ton", "tan": "ton",
    "meter": "m", "metre": "m", "meters": "m", "foot": "ft", "feet": "ft",
    "litre": "l", "liter": "l", "ltr": "l", "lt": "l",
    "bundle": "bundle", "roll": "roll", "packet": "packet", "pkt": "packet",
    "drum": "drum", "tin": "tin", "set": "set",
    "बोरी": "bag", "बोरा": "bag", "डिब्बा": "box", "डिब्बे": "box", "पीस": "pc",
    "किलो": "kg", "नग": "pc",
}
_UNITS_DN = {_dev_norm(k): v for k, v in _UNITS.items() if not k.isascii()}

# words that carry no item information
_STOP = {
    "hue", "hui", "hua", "huye", "hain", "hai", "ho", "gaya", "gayi", "gaye",
    "ka", "ki", "ke", "ko", "se", "me", "mein", "main", "par", "pe",
    "inme", "isme", "usme", "inmein", "ye", "yeh", "wo", "woh", "ek_",
    "aur", "and", "also", "bhi", "kuch", "kitne", "total", "count", "alag",
    "extra", "upar", "alawa", "among", "of", "the", "is", "are", "in",
    "mila", "mile", "aaya", "aaye", "aya", "aye", "wala", "wali", "number",
    "done", "finish", "finished", "khatam", "hogaya", "hogya", "gya",
    "है", "हैं", "हुए", "हुई", "हुआ", "और", "में", "से", "का", "की", "के", "अलग",
}

# phrases that signal the damaged units are EXTRA to the counted quantity
_EXTRA_SIGNALS = ["alag", "extra", "upar se", "ke alawa", "ke upar", "अलग", "extraa",
                  "baad me", "different"]
# phrases that signal damaged units are AMONG the counted quantity
_AMONG_SIGNALS = ["in me", "inme", "mein se", "me se", "isme", "usme", "among",
                  "inmein", "इनमें", "इसमें", "में से", "included", "shamil"]

# finish word
_DONE_WORDS = ["ho gaya", "hogaya", "ho gya", "hogya", "done", "khatam", "finish",
               "finished", "हो गया", "खत्म", "ख़त्म"]


@dataclass
class Reading:
    """One possible interpretation of the numbers in an utterance."""
    qty: Optional[int]
    damaged: Optional[int]
    damage_ambiguous: bool = False

    def key(self) -> tuple:
        return (self.qty, self.damaged)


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
    said_done: bool = False          # a real line that also ended with "ho gaya"
    notes: list[str] = field(default_factory=list)
    readings: list[Reading] = field(default_factory=list)

    @property
    def damage_count_missing(self) -> bool:
        return bool(self.damage_phrase) and self.damaged is None


_DONE_RE = re.compile(
    r"(?<!\w)(?:" + "|".join(re.escape(w) for w in sorted(_DONE_WORDS, key=len, reverse=True)) + r")(?!\w)")


def has_done_phrase(text: str) -> bool:
    """The finish phrase appears as whole words somewhere in the text."""
    return bool(_DONE_RE.search((text or "").lower()))


def is_done(text: str) -> bool:
    """True only when the finish phrase is the whole message ("ho gaya").

    "steel 40 piece ho gaya" is a real line followed by a finish phrase: it must
    be saved, not swallowed, so a message that also contains a number is not
    'done'. (parse_utterance flags it with said_done instead.)"""
    return has_done_phrase(text) and not find_numbers(text or "")


def _is_damage(tok: str) -> bool:
    if tok.isascii():
        return _skeleton(tok) in _DAMAGE_SK
    return _dev_norm(tok) in _DAMAGE_DN


def canonical_unit(text: Optional[str]) -> str:
    """Fold typed units ("Bags", "PCS", "bori", "nos") onto the canonical set so a
    challan unit and a spoken unit are compared like with like."""
    if not text:
        return ""
    raw = " ".join(text.split())
    for cand in (raw.lower(), raw.lower().rstrip("s")):
        hit = _UNITS.get(cand) or _UNITS_DN.get(_dev_norm(cand))
        if hit:
            return hit
    return raw.lower()


def _unit_of(tok: str) -> Optional[str]:
    if tok.isascii():
        return _UNITS.get(tok.lower())
    return _UNITS_DN.get(_dev_norm(tok))


def _signal(low: str) -> Optional[str]:
    if any(s in low for s in _EXTRA_SIGNALS):
        return "extra"
    if any(s in low for s in _AMONG_SIGNALS):
        return "among"
    return None


def _confidence(run: Optional[NumberRun]) -> float:
    if run is None or run.value is None:
        return 0.0
    toks = tokenize(run.text)
    if len(toks) == 1 and toks[0].kind == "num":
        return 1.0
    return 0.9 if run.words == 1 else 0.85


def _distance(run: NumberRun, dmg_idx: list[int]) -> int:
    return min(min(abs(run.t1 - 1 - d), abs(run.t0 - d)) for d in dmg_idx)


@dataclass
class _Analysis:
    toks: list
    runs: list[NumberRun]
    dmg_idx: list[int]
    qty_run: Optional[NumberRun]
    dmg_run: Optional[NumberRun]
    readings: list[Reading]
    signal: Optional[str]


def _analyse(text: str) -> _Analysis:
    toks = tokenize(text)
    runs = find_numbers(text)
    dmg_idx = [i for i, t in enumerate(toks) if _is_damage(t.text)]
    signal = _signal(text.lower())

    qty_run: Optional[NumberRun] = None
    dmg_run: Optional[NumberRun] = None
    extra_readings: list[Reading] = []

    if runs:
        if not dmg_idx or len(runs) == 1:
            qty_run = runs[0]
            # "sau do phate": one phrase that could be 102, or 100 + "2 damaged"
            if dmg_idx and qty_run.alt_split and _distance(qty_run, dmg_idx) <= 1:
                head, tail = qty_run.alt_split
                extra_readings = [
                    Reading(head, tail, damage_ambiguous=signal is None),
                    Reading(qty_run.value, None),
                ]
        else:
            best = min(runs, key=lambda r: (_distance(r, dmg_idx), r.t0))
            if _distance(best, dmg_idx) <= 3:
                dmg_run = best
            rest = [r for r in runs if r is not dmg_run]
            qty_run = rest[0] if rest else None

    qty = qty_run.value if qty_run else None
    damaged = dmg_run.value if dmg_run else None
    # "98 bag, 2 alag se phate": the damaged bags are EXTRA to the 98 counted, so
    # 100 physically arrived. (Readings built from "sau do phate" are left alone.)
    if signal == "extra" and qty is not None and damaged is not None and not extra_readings:
        qty = qty + damaged
    ambiguous = bool(dmg_idx) and damaged is not None and qty is not None and signal is None

    readings = extra_readings or [Reading(qty, damaged, ambiguous)]
    return _Analysis(toks, runs, dmg_idx, qty_run, dmg_run, readings, signal)


def parse_utterance(text: str, alternatives: Optional[list[str]] = None) -> Utterance:
    """Parse `text`. `alternatives` are the speech engine's other transcripts
    (best first); if they read the numbers differently, every distinct reading
    is kept so the ask-engine can ask instead of trusting the first."""
    u = Utterance(raw=text or "")
    if not text or not text.strip():
        return u
    if is_done(text):
        u.is_done = True
        return u
    u.said_done = has_done_phrase(text)

    a = _analyse(text)
    primary = a.readings[0]
    u.qty = primary.qty
    u.damaged = primary.damaged
    u.damage_ambiguous = primary.damage_ambiguous
    u.qty_confidence = _confidence(a.qty_run)
    if a.readings[0].qty != (a.qty_run.value if a.qty_run else None):
        u.qty_confidence = 0.85

    # --- unit, item text, damage phrase ---
    used = set()
    for r in a.runs:
        used.update(range(r.t0, r.t1))
    item_tokens = []
    for i, t in enumerate(a.toks):
        unit = _unit_of(t.text)
        if unit and u.unit is None and i not in used:
            u.unit = unit
        if i in used or unit or i in a.dmg_idx:
            continue
        low = t.text.lower()
        if low in _STOP or t.text in _STOP:
            continue
        item_tokens.append(t.text)
    u.item_text = " ".join(item_tokens).strip().lower() or None

    if a.dmg_idx:
        first = a.dmg_idx[0]
        end = first
        while end + 1 < len(a.toks) and a.toks[end + 1].text.lower() in {"hue", "hui", "hua", "huye", "gaya", "gayi", "gaye"}:
            end += 1
        u.damage_phrase = text[a.toks[first].start:a.toks[end].end]
    if a.signal:
        u.notes.append(f"damage marked {a.signal.upper()}")

    # --- every distinct reading, ours first, then the engine's alternatives ---
    seen = {r.key() for r in a.readings}
    readings = list(a.readings)
    for alt in (alternatives or [])[1:4]:
        if not alt or alt.strip() == text.strip():
            continue
        alt_a = _analyse(alt)
        for r in alt_a.readings:
            if r.qty is not None and r.key() not in seen:
                seen.add(r.key())
                readings.append(r)
    u.readings = readings
    return u
