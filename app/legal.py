"""
MSMED Act due-date logic — deliberately narrow and heavily gated.

What this does:
  * Decide whether a supplier is a PROTECTED MSME (micro/small, not a trader,
    with a Udyam number and a registration date on file).
  * Compute a WORKING payment due date as the EARLIEST of the applicable limits.

Hard invariants (tested):
  * If any eligibility input is missing -> status "not_determined", NO date.
  * The working due date can only ever move EARLIER. Drafting an objection must
    never push it later. `clamp_due_date` enforces this.
  * This is informational scaffolding, not legal advice. A keyless prototype
    cannot verify Udyam; the UI must say so.

Statutory basis used (MSMED Act s.15-16):
  * With a written agreement: pay by the agreed date, capped at 45 days from
    acceptance / deemed acceptance.
  * Without agreement: pay within 15 days of acceptance.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

PROTECTED_CATEGORIES = {"micro", "small"}
EXCLUDED_ACTIVITIES = {"trader_retail", "trader_wholesale"}

STATUTORY_CAP_DAYS = 45      # absolute cap when an agreement exists
NO_AGREEMENT_DAYS = 15       # due window when no written agreement


@dataclass
class Supplier:
    name: str
    category: str                 # micro|small|medium|unknown
    activity: str                 # manufacturer|service|trader_retail|trader_wholesale|unknown
    udyam_no: Optional[str] = None
    reg_date: Optional[date] = None


@dataclass
class DueDateResult:
    status: str                   # "determined" | "not_determined"
    protected: bool
    due_date: Optional[date] = None
    basis: str = ""               # human-readable explanation
    reasons: list[str] = None     # why not determined / why excluded


def is_protected(s: Supplier) -> tuple[bool, list[str]]:
    reasons = []
    if s.category not in PROTECTED_CATEGORIES:
        reasons.append(f"category '{s.category}' is not micro/small")
    if s.activity in EXCLUDED_ACTIVITIES:
        reasons.append(f"activity '{s.activity}' (trader) is excluded from "
                       "delayed-payment benefits")
    if not s.udyam_no:
        reasons.append("no Udyam registration number on file")
    if s.reg_date is None:
        reasons.append("no registration date on file")
    return (len(reasons) == 0), reasons


def working_due_date(
    s: Supplier,
    delivery_date: date,
    agreed_due_date: Optional[date] = None,
) -> DueDateResult:
    protected, reasons = is_protected(s)
    if not protected:
        return DueDateResult(
            status="not_determined", protected=False,
            reasons=reasons,
            basis="MSMED due date not shown: supplier is not an eligible MSME, "
                  "or required details are missing.",
        )

    # candidate limits
    candidates: list[tuple[date, str]] = []
    if agreed_due_date is not None:
        cap = delivery_date + timedelta(days=STATUTORY_CAP_DAYS)
        capped = min(agreed_due_date, cap)
        basis = (f"agreed date {agreed_due_date.isoformat()}"
                 if agreed_due_date <= cap
                 else f"45-day statutory cap ({cap.isoformat()}) — agreed date exceeds it")
        candidates.append((capped, basis))
    else:
        d = delivery_date + timedelta(days=NO_AGREEMENT_DAYS)
        candidates.append((d, f"15-day rule (no written agreement) from {delivery_date.isoformat()}"))

    due, basis = min(candidates, key=lambda c: c[0])
    return DueDateResult(status="determined", protected=True,
                         due_date=due, basis=basis, reasons=[])


def clamp_due_date(current: Optional[date], proposed: Optional[date]) -> Optional[date]:
    """Invariant guard: a due date may only move EARLIER, never later.

    Used anywhere a recomputation could otherwise push the date out (e.g. after
    an objection is drafted). Returns the earlier of the two known dates.
    """
    if current is None:
        return proposed
    if proposed is None:
        return current
    return min(current, proposed)
