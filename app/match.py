"""
Match a spoken utterance to the OPEN lines of this challan.

Narrowing to the current challan's open lines (not a global catalogue) is the
single biggest accuracy lever: the answer set is tiny. Strategy:

  1. alias_key(spoken item) exactly equals a line's canonical item  -> match
  2. the item is known but its line is already counted            -> already_received
  3. otherwise, if the spoken item's sound_key collides with an open line
     -> ambiguous, caller must ask "which item?"
  4. no confident match -> no match, caller asks with tap choices.

We never silently pick between two plausible lines. `alias_map` carries aliases
learned from storekeepers (normalised alias -> canonical item).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.parse.aliases import alias_key, normalize, sound_key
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
    label: str = ""          # human label, e.g. "Cement (OPC 53)"


@dataclass
class MatchResult:
    line: Optional[ChallanLine]
    ambiguous: bool = False
    candidates: Optional[list[ChallanLine]] = None   # when ambiguous / no match
    reason: str = ""
    received_line: Optional[ChallanLine] = None      # matched, but already counted
    resolved_item: Optional[str] = None              # canonical item if the word was known


def open_lines(lines: list[ChallanLine]) -> list[ChallanLine]:
    return [ln for ln in lines if not ln.received]


def resolve_alias(spoken: str, alias_map: Optional[dict] = None) -> Optional[str]:
    """Try the whole phrase, then each token (tolerates filler words)."""
    if not spoken:
        return None
    whole = alias_key(spoken, alias_map)
    if whole is not None:
        return whole
    for tok in spoken.split():
        k = alias_key(tok, alias_map)
        if k is not None:
            return k
    return None


def match_utterance(
    u: Utterance,
    lines: list[ChallanLine],
    alias_map: Optional[dict] = None,
    forced_line_id: Optional[int] = None,
) -> MatchResult:
    """Match `u` to a line. `forced_line_id` is a human's explicit choice from a
    "which item?" question; it must name an open line."""
    opens = open_lines(lines)

    if forced_line_id is not None:
        forced = next((ln for ln in opens if ln.line_id == forced_line_id), None)
        if forced is not None:
            return MatchResult(forced, reason="human_choice", resolved_item=forced.item)
        return MatchResult(None, candidates=opens, reason="forced_line_not_open")

    if not opens and not any(ln.received for ln in lines):
        return MatchResult(None, candidates=[], reason="no_lines")

    spoken = u.item_text or ""
    key = resolve_alias(spoken, alias_map)

    # 1. exact alias match against an open line
    if key is not None:
        exact = [ln for ln in opens if ln.item == key]
        if len(exact) == 1:
            return MatchResult(exact[0], reason="alias_exact", resolved_item=key)
        if len(exact) > 1:
            return MatchResult(None, ambiguous=True, candidates=exact,
                               reason="duplicate_item_lines", resolved_item=key)
        # 2. known item, but its line is already counted
        done = [ln for ln in lines if ln.received and ln.item == key]
        if done:
            return MatchResult(None, candidates=opens, reason="already_received",
                               received_line=done[0], resolved_item=key)
        # known item word, but it is not on this challan at all
        return MatchResult(None, candidates=opens, reason="not_on_challan",
                           resolved_item=key)

    # 3. sound-key near-twin detection among open lines
    if spoken:
        sk = sound_key(spoken)
        twins = [ln for ln in opens if sk != "" and sound_key(ln.item) == sk]
        if twins:
            return MatchResult(None, ambiguous=True, candidates=twins,
                               reason="sound_near_twins" if len(twins) > 1
                               else "sound_single_unconfirmed")

    # 4. nothing confident
    return MatchResult(None, candidates=opens, reason="no_match")


__all__ = ["ChallanLine", "MatchResult", "match_utterance", "open_lines",
           "resolve_alias", "normalize"]
