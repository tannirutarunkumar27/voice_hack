"""
The ask-engine: decide whether a spoken line can be SAVED silently or must
raise a QUESTION. This is the heart of the product.

Rule: ask only when something is doubtful or costly. A clean, cheap, matching
line saves with no interruption. Every decision is logged (asked flag) so the
measurement harness can report questions-per-receipt.

Question kinds (in the order they are checked):
  which_item        - no / ambiguous / unlisted item match
  already_counted   - the item's line was already counted in this receipt
  which_reading     - the numbers could be read two ways (or the speech engine's
                      alternatives disagree)
  unreadable_count  - quantity could not be read
  unit_mismatch     - spoken unit differs from the challan's unit
  damage_count      - a damage word was said but no damage count
  among_or_extra    - damage present but among-vs-extra unknown
  confirm_count     - counted != challan_qty (shortage / excess)
  confirm_part_ship - challan < ordered (part shipment, or a short supply?)
  confirm_value     - line value above the high-value threshold
  confirm_all       - only when the person turned on "confirm every count"

Questions chain: each answer is passed back in `answered`, so a human who
resolves "among or extra?" is still asked about a count mismatch they have not
yet seen, but is never asked the same thing twice.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Optional

from app.match import ChallanLine, MatchResult
from app.parse.numbers import to_hindi_words
from app.parse.utterance import Utterance, canonical_unit

# Above this rupee value for a single line, always confirm the count even if it
# matches the challan. Set so ordinary bulk lines save silently and only an
# unusually costly line is double-checked. Configurable per deployment.
HIGH_VALUE_THRESHOLD = 50000.0

# Answers that depend on the counted number; they are void if the count changes.
COUNT_DEPENDENT = {"confirm_count", "confirm_value", "confirm_all"}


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
    # True: receiver agreed the challan is an intended part shipment.
    # False: receiver says the supplier short-supplied against the order.
    # None: not applicable / not asked.
    part_ship: Optional[bool] = None
    label: str = ""


@dataclass
class Question:
    kind: str
    prompt: str
    options: list[str]
    line_id: Optional[int] = None
    draft: dict = field(default_factory=dict)   # values to echo back on resolve


@dataclass
class Decision:
    saved: Optional[ReceiptLine] = None
    question: Optional[Question] = None

    @property
    def needs_question(self) -> bool:
        return self.question is not None


def _draft(line: Optional[ChallanLine], counted, damaged, answered, ctx=None, extra=None) -> dict:
    """Everything the client must send back to resume the question chain."""
    d = {"counted": counted, "damaged": damaged, "answered": sorted(answered),
         "counted_words": to_hindi_words(counted)}
    if line is not None:
        d["line_id"] = line.line_id
    if ctx:
        d.update(ctx)
    if extra:
        d.update(extra)
    return d


def decide(
    u: Utterance,
    mr: MatchResult,
    high_value_threshold: float = HIGH_VALUE_THRESHOLD,
    answered: Iterable[str] = (),
    confirm_all: bool = False,
) -> Decision:
    """Decide for a freshly spoken line."""
    answered = set(answered)

    # --- item resolution first ---
    if mr.received_line is not None:
        rl = mr.received_line
        return Decision(question=Question(
            kind="already_counted",
            prompt=f"{rl.label or rl.item} is already counted. Correct it?",
            options=["Correct the count", "Cancel"],
            line_id=rl.line_id,
            draft={"line_id": rl.line_id},
        ))

    if mr.line is None:
        opts = [c.line_id for c in (mr.candidates or [])]
        names = {c.line_id: (c.label or c.item) for c in (mr.candidates or [])}
        if mr.reason == "not_on_challan":
            prompt = "That item is not on this challan. Which line did you mean?"
        else:
            prompt = "Which item did you mean?"
        return Decision(question=Question(
            kind="which_item",
            prompt=prompt,
            options=[names[i] for i in opts],
            draft={"item_text": u.item_text, "line_ids": opts,
                   "counted": u.qty, "damaged": u.damaged,
                   "answered": sorted(answered)},
        ))

    # --- the same words can be read two ways (or alternatives disagree) ---
    if len(u.readings) > 1 and "which_reading" not in answered:
        def label(r) -> str:
            if r.qty is None:
                return "Count not clear (I will ask for it)"
            text = f"{r.qty} {mr.line.unit}"
            return text + (f", {r.damaged} damaged" if r.damaged is not None else "")
        return Decision(question=Question(
            kind="which_reading",
            prompt="I heard it more than one way. Which is right?",
            options=[label(r) for r in u.readings],
            line_id=mr.line.line_id,
            draft=_draft(mr.line, None, None, answered, extra={
                "readings": [{"counted": r.qty, "damaged": r.damaged,
                              "damage_ambiguous": r.damage_ambiguous}
                             for r in u.readings],
                "damage_phrase": u.damage_phrase,
                "spoken_unit": u.unit,
                "raw": u.raw}),
        ))

    return decide_line(
        mr.line, u.qty, u.damaged if u.damaged is not None else 0,
        damage_phrase=u.damage_phrase,
        damage_ambiguous=u.damage_ambiguous,
        damage_unknown=u.damage_count_missing,
        spoken_unit=u.unit,
        answered=answered, raw=u.raw,
        high_value_threshold=high_value_threshold, confirm_all=confirm_all,
    )


def decide_line(
    line: ChallanLine,
    counted: Optional[int],
    damaged: int = 0,
    *,
    damage_phrase: Optional[str] = None,
    damage_ambiguous: bool = False,
    damage_unknown: bool = False,
    spoken_unit: Optional[str] = None,
    answered: Iterable[str] = (),
    raw: str = "",
    part_ship: Optional[bool] = None,
    high_value_threshold: float = HIGH_VALUE_THRESHOLD,
    confirm_all: bool = False,
) -> Decision:
    """Run the quantity checks for an already-identified line."""
    answered = set(answered)
    label = line.label or line.item
    ctx = {"damage_ambiguous": damage_ambiguous, "damage_phrase": damage_phrase,
           "damage_unknown": damage_unknown, "part_ship": part_ship,
           "spoken_unit": spoken_unit, "raw": raw, "confirm_all": confirm_all}

    # --- quantity must be readable ---
    if counted is None:
        return Decision(question=Question(
            kind="unreadable_count",
            prompt=f"{label}: how many {line.unit}? The count was not clear.",
            options=["Enter the number"],
            line_id=line.line_id,
            draft=_draft(line, None, damaged, answered, ctx),
        ))

    # --- spoken unit differs from the challan unit ("50 kilo" vs "bag") ---
    if (spoken_unit and line.unit and canonical_unit(spoken_unit) != canonical_unit(line.unit)
            and "unit_mismatch" not in answered):
        return Decision(question=Question(
            kind="unit_mismatch",
            prompt=(f"{label}: you said {counted} {spoken_unit}, but the challan "
                    f"counts in {line.unit}. How many {line.unit}?"),
            options=[f"{counted} {line.unit}", "Enter the number"],
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx),
        ))

    # --- a damage word was said but no count: never save "0 damaged" ---
    if damage_unknown and "damage_count" not in answered:
        return Decision(question=Question(
            kind="damage_count",
            prompt=f"{label}: some were {damage_phrase or 'damaged'}. How many?",
            options=["Enter the number"],
            line_id=line.line_id,
            draft=_draft(line, counted, None, answered, ctx),
        ))

    # --- damage ambiguity: among or extra? (also: damage cannot exceed count) ---
    impossible_among = damaged > counted
    if damaged > 0 and (damage_ambiguous or impossible_among) \
            and "among_or_extra" not in answered:
        phrase = damage_phrase or "damaged"
        options = [f"Among the {counted}", f"Extra ({counted} + {damaged})"]
        if impossible_among:
            options = [f"Extra ({counted} + {damaged})"]
        return Decision(question=Question(
            kind="among_or_extra",
            prompt=(f"{damaged} {line.unit} {phrase}. Are these among the "
                    f"{counted} counted, or extra?"),
            options=options,
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx,
                         {"among_possible": not impossible_among}),
        ))

    # --- count vs challan mismatch (shortage / excess) ---
    if counted != line.challan_qty and "confirm_count" not in answered:
        diff = line.challan_qty - counted
        word = "short" if diff > 0 else "excess"
        return Decision(question=Question(
            kind="confirm_count",
            prompt=(f"{label}: challan says {line.challan_qty} {line.unit}, you "
                    f"counted {counted} ({abs(diff)} {word}). Is that right?"),
            options=[f"Yes, {counted}", "Count again"],
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx),
        ))

    # --- part shipment: challan intentionally less than ordered ---
    if line.challan_qty < line.ordered_qty and "confirm_part_ship" not in answered:
        return Decision(question=Question(
            kind="confirm_part_ship",
            prompt=(f"{label}: ordered {line.ordered_qty}, but the challan lists "
                    f"{line.challan_qty}. Is this a part shipment you agreed to, "
                    f"or is the supplier short?"),
            options=["Part shipment, balance to follow", "Supplier is short"],
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx),
        ))

    # --- high-value line: confirm even when it matches ---
    if (counted * line.unit_price >= high_value_threshold
            and "confirm_value" not in answered):
        return Decision(question=Question(
            kind="confirm_value",
            prompt=(f"{label}: {counted} {line.unit} "
                    f"(₹{int(counted * line.unit_price):,}). Confirm this "
                    f"high-value line?"),
            options=[f"Yes, {counted}", "Count again"],
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx),
        ))

    # --- opt-in: read every count back before it is saved (slower, safer) ---
    if confirm_all and "confirm_all" not in answered:
        extra = f", {damaged} damaged" if damaged else ""
        return Decision(question=Question(
            kind="confirm_all",
            prompt=f"{label}: {counted} {line.unit}{extra}. Is that right?",
            options=[f"Yes, {counted}", "Count again"],
            line_id=line.line_id,
            draft=_draft(line, counted, damaged, answered, ctx),
        ))

    # --- clean (or fully answered): save ---
    return Decision(saved=_build_line(
        line, counted, damaged, asked=bool(answered), raw=raw, part_ship=part_ship))


def resolve(line: ChallanLine, counted: int, damaged: int,
            raw: str = "", part_ship: Optional[bool] = None) -> ReceiptLine:
    """Build a receipt line after a human answered every question."""
    return _build_line(line, counted, damaged, asked=True, raw=raw, part_ship=part_ship)


def _build_line(line: ChallanLine, counted: int, damaged: int, asked: bool,
                raw: str = "", part_ship: Optional[bool] = None) -> ReceiptLine:
    return ReceiptLine(
        line_id=line.line_id,
        item=line.item,
        ordered_qty=line.ordered_qty,
        challan_qty=line.challan_qty,
        counted_qty=counted,
        damaged_qty=damaged,
        accepted_qty=max(counted - damaged, 0),
        unit=line.unit,
        asked=asked,
        raw_transcript=raw,
        part_ship=part_ship,
        label=line.label or line.item,
    )
