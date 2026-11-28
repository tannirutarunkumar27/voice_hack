"""
Build the receipt note and discrepancy list from saved receipt lines.

Discrepancy kinds:
  shortage      - counted < challan_qty
  excess        - counted > challan_qty
  damage        - damaged_qty > 0
  part_shipment - challan_qty < ordered_qty (informational, NOT a shortage)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from app.decide import ReceiptLine


@dataclass
class Discrepancy:
    line_id: int
    item: str
    kind: str
    detail: str
    label: str = ""


@dataclass
class ReceiptSummary:
    lines: list[ReceiptLine]
    discrepancies: list[Discrepancy] = field(default_factory=list)
    total_lines: int = 0
    lines_asked: int = 0

    @property
    def has_discrepancies(self) -> bool:
        return len(self.discrepancies) > 0


def build_summary(lines: list[ReceiptLine]) -> ReceiptSummary:
    discs: list[Discrepancy] = []
    for ln in lines:
        name = ln.label or ln.item
        if ln.counted_qty < ln.challan_qty:
            discs.append(Discrepancy(
                ln.line_id, ln.item, "shortage", label=name, detail=f"challan {ln.challan_qty} {ln.unit}, received {ln.counted_qty} "
                f"({ln.challan_qty - ln.counted_qty} short)"))
        elif ln.counted_qty > ln.challan_qty:
            discs.append(Discrepancy(
                ln.line_id, ln.item, "excess", label=name, detail=f"challan {ln.challan_qty} {ln.unit}, received {ln.counted_qty} "
                f"({ln.counted_qty - ln.challan_qty} excess)"))

        if ln.damaged_qty > 0:
            discs.append(Discrepancy(
                ln.line_id, ln.item, "damage", label=name, detail=f"{ln.damaged_qty} {ln.unit} damaged; accepted {ln.accepted_qty}"))

        if ln.challan_qty < ln.ordered_qty:
            if ln.part_ship is False:
                # Receiver says this was NOT an agreed part shipment: the
                # supplier short-supplied against the order. Objection-eligible.
                discs.append(Discrepancy(
                ln.line_id, ln.item, "shortage", label=name, detail=f"ordered {ln.ordered_qty}, challan lists only "
                    f"{ln.challan_qty} ({ln.ordered_qty - ln.challan_qty} short "
                    f"of the order; receiver did not agree a part shipment)"))
            else:
                discs.append(Discrepancy(
                ln.line_id, ln.item, "part_shipment", label=name, detail=f"ordered {ln.ordered_qty}, this challan {ln.challan_qty} "
                    f"(part shipment, balance pending)"))

    return ReceiptSummary(
        lines=lines,
        discrepancies=discs,
        total_lines=len(lines),
        lines_asked=sum(1 for ln in lines if ln.asked),
    )
