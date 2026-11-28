"""
MaalCheck FastAPI app: serves the web page and the receiving API.

Pipeline per spoken line:
  transcript -> parse_utterance -> match_utterance -> decide
    -> either a saved ReceiptLine, or a Question for the UI to resolve.

No secret keys. Speech recognition happens in the browser (Web Speech API);
the server does the parsing, matching and decision logic.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

from app import db
from app.decide import decide, resolve as resolve_line
from app.legal import Supplier, working_due_date
from app.match import ChallanLine, match_utterance
from app.objection import build_objection
from app.parse.utterance import parse_utterance
from app.receipt import build_summary

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="MaalCheck", version="0.1.0", lifespan=lifespan)


# --- request models --------------------------------------------------------
class StartReq(BaseModel):
    challan_id: int


class LineReq(BaseModel):
    transcript: str
    ms_to_save: Optional[int] = None


class ResolveReq(BaseModel):
    line_id: int
    counted: int
    damaged: int = 0
    ms_to_save: Optional[int] = None


class FinalizeReq(BaseModel):
    reason: Optional[str] = None


# --- helpers ---------------------------------------------------------------
def _challan_lines(challan_id: int, receipt_id: int) -> list[ChallanLine]:
    data = db.get_challan(challan_id)
    if not data:
        raise HTTPException(404, "challan not found")
    done = db.saved_line_ids(receipt_id)
    return [
        ChallanLine(
            line_id=l["id"], item=l["item"], ordered_qty=l["ordered_qty"],
            challan_qty=l["challan_qty"], unit=l["unit"],
            unit_price=l["unit_price"], received=(l["id"] in done),
        )
        for l in data["lines"]
    ]


def _line_label(challan_id: int, line_id: int) -> str:
    data = db.get_challan(challan_id)
    for l in data["lines"]:
        if l["id"] == line_id:
            return l["item_label"]
    return str(line_id)


# --- API -------------------------------------------------------------------
@app.get("/api/deliveries")
def deliveries():
    return db.list_challans()


@app.get("/api/challan/{challan_id}")
def challan(challan_id: int):
    data = db.get_challan(challan_id)
    if not data:
        raise HTTPException(404, "challan not found")
    return data


@app.post("/api/receipt/start")
def start(req: StartReq):
    data = db.get_challan(req.challan_id)
    if not data:
        raise HTTPException(404, "challan not found")
    rid = db.create_receipt(req.challan_id, _now())
    return {"receipt_id": rid, "challan": data}


@app.post("/api/receipt/{receipt_id}/line")
def add_line(receipt_id: int, req: LineReq):
    rec = db.get_receipt(receipt_id)
    if not rec:
        raise HTTPException(404, "receipt not found")

    u = parse_utterance(req.transcript)
    if u.is_done:
        return {"status": "done"}

    lines = _challan_lines(rec["challan_id"], receipt_id)
    mr = match_utterance(u, lines)
    d = decide(u, mr)

    if d.needs_question:
        q = d.question
        return {
            "status": "question",
            "kind": q.kind,
            "prompt": q.prompt,
            "options": q.options,
            "line_id": q.line_id,
            "draft": q.draft,
            "transcript": req.transcript,
        }

    db.save_receipt_line(receipt_id, d.saved, req.ms_to_save)
    return {"status": "saved", "line": _saved_payload(d.saved)}


@app.post("/api/receipt/{receipt_id}/resolve")
def resolve(receipt_id: int, req: ResolveReq):
    rec = db.get_receipt(receipt_id)
    if not rec:
        raise HTTPException(404, "receipt not found")
    lines = _challan_lines(rec["challan_id"], receipt_id)
    target = next((l for l in lines if l.line_id == req.line_id), None)
    if target is None:
        raise HTTPException(400, "line not open or not found")
    rl = resolve_line(target, counted=req.counted, damaged=req.damaged,
                      raw="(resolved by tap/keypad)")
    db.save_receipt_line(receipt_id, rl, req.ms_to_save)
    return {"status": "saved", "line": _saved_payload(rl)}


@app.post("/api/receipt/{receipt_id}/finalize")
def finalize(receipt_id: int, req: FinalizeReq):
    rec = db.get_receipt(receipt_id)
    if not rec:
        raise HTTPException(404, "receipt not found")
    data = db.get_challan(rec["challan_id"])
    saved = db.get_receipt_lines(receipt_id)

    # rebuild ReceiptLine objects for the summary
    from app.decide import ReceiptLine
    rlines = [
        ReceiptLine(
            line_id=s["challan_line_id"], item=s["item"],
            ordered_qty=s["ordered_qty"], challan_qty=s["challan_qty"],
            counted_qty=s["counted_qty"], damaged_qty=s["damaged_qty"],
            accepted_qty=s["accepted_qty"], unit=s["unit"],
            asked=bool(s["asked"]), raw_transcript=s["raw_transcript"],
        )
        for s in saved
    ]
    summary = build_summary(rlines)

    # --- due date (gated) ---
    sup = data["supplier"]
    supplier = Supplier(
        name=sup["name"], category=sup["category"], activity=sup["activity"],
        udyam_no=sup["udyam_no"],
        reg_date=date.fromisoformat(sup["reg_date"]) if sup["reg_date"] else None,
    )
    delivery = date.fromisoformat(data["challan"]["delivery_date"])
    agreed = data["challan"].get("agreed_due_date")
    agreed_date = date.fromisoformat(agreed) if agreed else None
    due = working_due_date(supplier, delivery, agreed_date)

    # --- objection draft (only if discrepancies + reason) ---
    obj = build_objection(summary, sup["name"], data["challan"]["challan_no"],
                          delivery, reason=req.reason or "")

    db.finalize_receipt(receipt_id, _now())

    return {
        "status": "final",
        "supplier": {"name": sup["name"], "category": sup["category"],
                     "activity": sup["activity"]},
        "challan_no": data["challan"]["challan_no"],
        "delivery_date": data["challan"]["delivery_date"],
        "receipt_lines": [_labelled(rec["challan_id"], _saved_payload(l)) for l in rlines],
        "discrepancies": [
            {"item": d.item, "kind": d.kind, "detail": d.detail}
            for d in summary.discrepancies
        ],
        "lines_total": summary.total_lines,
        "lines_asked": summary.lines_asked,
        "due_date": {
            "status": due.status, "protected": due.protected,
            "date": due.due_date.isoformat() if due.due_date else None,
            "basis": due.basis, "reasons": due.reasons or [],
        },
        "objection": {
            "draftable": obj.draftable, "note": obj.note,
            "body_text": obj.body_text, "supplier_copy": obj.supplier_copy,
            "sent": obj.sent, "reason": obj.reason,
        },
    }


def _saved_payload(rl) -> dict:
    return {
        "line_id": rl.line_id, "item": rl.item,
        "ordered_qty": rl.ordered_qty, "challan_qty": rl.challan_qty,
        "counted_qty": rl.counted_qty, "damaged_qty": rl.damaged_qty,
        "accepted_qty": rl.accepted_qty, "unit": rl.unit, "asked": rl.asked,
    }


def _labelled(challan_id: int, payload: dict) -> dict:
    payload["item_label"] = _line_label(challan_id, payload["line_id"])
    return payload


# --- static web page (mounted last so /api/* wins) -------------------------
@app.get("/")
def index():
    return FileResponse(str(WEB_DIR / "index.html"))


app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
