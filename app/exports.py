"""
Receipt exports.

CSV is the supported hand-off: one row per challan line with the fields a GRN
needs. It opens in Excel, imports into Tally through its Excel-import column
mapping, and attaches to an email.

Tally's own XML format for a Receipt Note was NOT generated: its exact layout
could not be verified without a sample exported from the client's own Tally, and
a wrong file would be worse than none. The columns below use plain names so an
accountant can map them once.
"""

from __future__ import annotations

import csv
import io

_COLUMNS = [
    "grn_no", "challan_no", "po_no", "vehicle_no", "supplier", "delivery_date",
    "item_code", "item_name", "unit", "ordered_qty", "challan_qty", "received_qty",
    "damaged_qty", "accepted_qty", "flags", "received_by", "record_check_code",
]


def _safe(v) -> str:
    """Neutralise spreadsheet formulas in user-supplied text (=, +, -, @)."""
    s = "" if v is None else str(v)
    if s[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + s
    return s


def grn_csv(result: dict, item_codes: dict[int, str]) -> str:
    """`item_codes` maps challan line id -> canonical item code."""
    flags_by_line: dict[int, list[str]] = {}
    for d in result["discrepancies"]:
        flags_by_line.setdefault(d["line_id"], []).append(d["kind"])
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(_COLUMNS)
    for l in result["receipt_lines"]:
        w.writerow([_safe(x) for x in [
            result["grn_no"], result["challan_no"], result.get("po_no"),
            result.get("vehicle_no"), result["supplier"]["name"], result["delivery_date"],
            item_codes.get(l["line_id"], l["item"]), l["label"], l["unit"],
            l["ordered_qty"], l["challan_qty"], l["counted_qty"], l["damaged_qty"],
            l["accepted_qty"], ";".join(flags_by_line.get(l["line_id"], [])),
            result.get("received_by"), (result["audit"].get("check_code") or "")[:12]]])
    return buf.getvalue()
