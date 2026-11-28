"""
The ask-engine: decide whether a spoken line can be SAVED silently or must
raise a QUESTION. This is the heart of the product.

Rule: ask only when something is doubtful or costly. A clean, cheap, matching
line saves with no interruption. Every decision is logged (asked flag) so the
measurement harness can report questions-per-receipt.

Question kinds (in priority order):
  which_item        - no/ambiguous item match
  unreadable_count  - quantity could not be read
  among_or_extra    - damage present but among-vs-extra unknown
  confirm_count     - counted != challan_qty (shortage/excess)
  confirm_part_ship - challan < ordered (part shipment, confirm intentional)
  confirm_value     - line value above the high-value threshold
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.match import ChallanLine, MatchResult
from app.parse.utterance import Utterance

# Above this rupee value for a single line, always confirm the count even if it
# matches the challan. Set so ordinary bulk lines save silently and only an
# unusually costly line is double-checked. Configurable per deployment.
HIGH_VALUE_THRESHOLD = 50000.0


@dataclass
class ReceiptLine:
    line_id: int
    item: str
    ordered_qty: int
    challan_qty: int
    counted_qty: int
    damaged_qty: int
    accepted_qty: int
    unit: str
    asked: bool
    raw_transcript: str


@dataclass
class Question:
    kind: str
    prompt: str
    options: list[str]
    line_id: Optional[int] = None
    draft: Optional[dict] = None   # provisional values to echo back on resolve


@dataclass
class Decision:
    saved: Optional[ReceiptLine] = None
    question: Optional[Question] = None

    @property
    def needs_question(self) -> bool:
        return self.question is not None


def decide(u: Utterance, mr: MatchResult,
           high_value_threshold: float = HIGH_VALUE_THRESHOLD) -> Decision:
    # --- item resolution first ---
    if mr.line is None:
        opts = [c.item for c in (mr.candidates or [])]
        return Decision(question=Question(
            kind="which_item",
            prompt="Kaunsa item? (Which item did you mean?)",
            options=opts or ["(type item)"],
        ))

    line = mr.line

    # --- quantity must be readable ---
    if u.qty is None:
        return Decision(question=Question(
            kind="unreadable_count",
            prompt=f"{line.item}: kitne {line.unit}? (couldn't read the count)",
            options=["(enter number)"],
            line_id=line.line_id,
        ))

    counted = u.qty
    damaged = u.damaged or 0

    # --- damage ambiguity: among or extra? ---
    if u.damage_ambiguous:
        return Decision(question=Question(
            kind="among_or_extra",
            prompt=(f"{damaged} {line.unit} {u.damage_phrase or 'damaged'} — "
                    f"are these AMONG the {counted}, or EXTRA?"),
            options=[f"among the {counted}", f"extra ({counted}+{damaged})"],
            line_id=line.line_id,
            draft={"counted": counted, "damaged": damaged},
        ))

    accepted = counted - damaged

    # --- count vs challan mismatch (shortage/excess) ---
    if counted != line.challan_qty:
        kind = "confirm_count"
        diff = line.challan_qty - counted
        word = "kam (short)" if diff > 0 else "zyada (excess)"
        return Decision(question=Question(
            kind=kind,
            prompt=(f"{line.item}: challan says {line.challan_qty} {line.unit}, "
                    f"you counted {counted} ({abs(diff)} {word}). Confirm?"),
            options=[f"yes, {counted}", f"re-count"],
            line_id=line.line_id,
            draft={"counted": counted, "damaged": damaged},
        ))

    # --- part shipment: challan intentionally less than ordered ---
    if line.challan_qty < line.ordered_qty:
        return Decision(question=Question(
            kind="confirm_part_ship",
            prompt=(f"{line.item}: ordered {line.ordered_qty}, this challan has "
                    f"{line.challan_qty}. Part shipment (not a shortage)?"),
            options=["yes, part shipment", "no, this is short"],
            line_id=line.line_id,
            draft={"counted": counted, "damaged": damaged},
        ))

    # --- high-value line: confirm even when it matches ---
    if counted * line.unit_price >= high_value_threshold:
        return Decision(question=Question(
            kind="confirm_value",
            prompt=(f"{line.item}: {counted} {line.unit} "
                    f"(₹{int(counted * line.unit_price):,}). Confirm this high-value line?"),
            options=[f"yes, {counted}", "re-count"],
            line_id=line.line_id,
            draft={"counted": counted, "damaged": damaged},
        ))

    # --- clean, cheap, matching: save silently ---
    return Decision(saved=_build_line(line, u, counted, damaged, asked=False))


def resolve(line: ChallanLine, counted: int, damaged: int,
            raw: str = "") -> ReceiptLine:
    """Build a receipt line after a human answered a question."""
    return _build_line(line, None, counted, damaged, asked=True, raw=raw)


def _build_line(line: ChallanLine, u: Optional[Utterance],
                counted: int, damaged: int, asked: bool,
                raw: str = "") -> ReceiptLine:
    return ReceiptLine(
        line_id=line.line_id,
        item=line.item,
        ordered_qty=line.ordered_qty,
        challan_qty=line.challan_qty,
        counted_qty=counted,
        damaged_qty=damaged,
        accepted_qty=counted - damaged,
        unit=line.unit,
        asked=asked,
        raw_transcript=raw or (u.raw if u else ""),
    )
