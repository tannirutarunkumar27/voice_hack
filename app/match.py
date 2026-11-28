"""
Match a spoken utterance to the OPEN lines of this challan.

Narrowing to the current challan's open lines (not a global catalogue) is the
single biggest accuracy lever: the answer set is tiny. Strategy:

  1. alias_key(spoken item) exactly equals a line's canonical item  -> match
  2. otherwise, if the spoken item's sound_key collides with >1 open line
     (near-twins) -> ambiguous, caller must ask "which item?"
  3. no confident match -> no match, caller asks with tap choices.

We never silently pick between two plausible lines.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.parse.aliases import alias_key, sound_key
from app.parse.utterance import Utterance


@dataclass
class ChallanLine:
    line_id: int
    item: str          # canonical item token, e.g. "cement"
    ordered_qty: int
    challan_qty: int
    unit: str
    unit_price: float
    received: bool = False   # already counted in this receipt?


@dataclass
class MatchResult:
    line: Optional[ChallanLine]
    ambiguous: bool = False
    candidates: Optional[list[ChallanLine]] = None   # when ambiguous / no match
    reason: str = ""


def open_lines(lines: list[ChallanLine]) -> list[ChallanLine]:
    return [ln for ln in lines if not ln.received]


def _resolve_alias(spoken: str):
    """Try the whole phrase, then each token — tolerant of filler words."""
    if not spoken:
        return None
    whole = alias_key(spoken)
    if whole is not None:
        return whole
    for tok in spoken.split():
        k = alias_key(tok)
        if k is not None:
            return k
    return None


def match_utterance(u: Utterance, lines: list[ChallanLine]) -> MatchResult:
    opens = open_lines(lines)
    if not opens:
        return MatchResult(None, candidates=[], reason="no_open_lines")

    spoken = u.item_text or ""
    key = _resolve_alias(spoken)

    # 1. exact alias match against an open line
    if key is not None:
        exact = [ln for ln in opens if ln.item == key]
        if len(exact) == 1:
            return MatchResult(exact[0], reason="alias_exact")
        if len(exact) > 1:
            return MatchResult(None, ambiguous=True, candidates=exact,
                               reason="duplicate_item_lines")

    # 2. sound-key near-twin detection among open lines
    if spoken:
        sk = sound_key(spoken)
        twins = [ln for ln in opens if sound_key(ln.item) == sk and sk != ""]
        if len(twins) == 1:
            # one soundalike, but no exact alias -> still ask to be safe on short names
            return MatchResult(None, ambiguous=True, candidates=twins,
                               reason="sound_single_unconfirmed")
        if len(twins) > 1:
            return MatchResult(None, ambiguous=True, candidates=twins,
                               reason="sound_near_twins")

    # 3. nothing confident
    return MatchResult(None, candidates=opens, reason="no_match")
