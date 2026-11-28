"""
Objection draft generator — fixed template, no language model.

Discipline from the plan:
  * Draft ONLY from lines that have a recorded discrepancy (shortage/excess/
    damage). Never draft from clean lines.
  * Requires a human-stated reason; stays UNSENT (sent=False).
  * Includes a supplier copy and a resolved_date field.
  * NEVER mentions "extra days gained" and never alters the payment due date.
  * A person sends it. The app only drafts.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

from app.receipt import ReceiptSummary

OBJECTION_KINDS = {"shortage", "excess", "damage"}  # part_shipment is NOT an objection


@dataclass
class ObjectionDraft:
    body_text: str
    reason: str
    sent: bool = False
    supplier_copy: str = ""
    resolved_date: Optional[date] = None
    draftable: bool = True
    note: str = ""


def build_objection(
    summary: ReceiptSummary,
    supplier_name: str,
    challan_no: str,
    delivery_date: date,
    reason: str,
) -> ObjectionDraft:
    flagged = [d for d in summary.discrepancies if d.kind in OBJECTION_KINDS]

    if not flagged:
        return ObjectionDraft(
            body_text="", reason=reason, draftable=False,
            note="No shortage/excess/damage recorded — nothing to object to.")

    if not reason or not reason.strip():
        return ObjectionDraft(
            body_text="", reason="", draftable=False,
            note="A stated reason is required before an objection can be drafted.")

    lines = "\n".join(f"  - {d.label or d.item}: {d.detail}" for d in flagged)
    body = (
        f"To: {supplier_name}\n"
        f"Subject: Objection on goods received against challan {challan_no} "
        f"dated {delivery_date.isoformat()}\n\n"
        f"On inspection at receipt, the following discrepancies were recorded:\n"
        f"{lines}\n\n"
        f"Reason stated by receiver: {reason}\n\n"
        f"This is a recorded objection raised at the time of receipt. Please "
        f"treat the affected quantities as not accepted pending resolution. "
        f"A copy has been retained by the receiver.\n\n"
        f"[DRAFT — not sent. Review and send manually.]"
    )
    supplier_copy = body.replace("[DRAFT — not sent. Review and send manually.]",
                                 "[Receiver's copy]")
    return ObjectionDraft(
        body_text=body, reason=reason, sent=False,
        supplier_copy=supplier_copy, resolved_date=None, draftable=True)
