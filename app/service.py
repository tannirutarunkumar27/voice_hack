"""
Service layer: the business rules, independent of HTTP.

Every public function takes an open connection (inside `db.tx()` for writes), so
the row change, its audit event and the idempotency record commit together.
"""

from __future__ import annotations

import csv
import io
from datetime import date
from typing import Optional

from app import audit, db
from app.decide import (COUNT_DEPENDENT, Decision, ReceiptLine, decide, decide_line,
                        resolve as build_resolved)
from app.legal import Supplier, working_due_date
from app.match import ChallanLine, match_utterance
from app.objection import build_objection
from app.parse.utterance import parse_utterance
from app.receipt import build_summary
from app.schemas import (ChallanIn, ChallanLineIn, CorrectIn, FinalizeIn, LineIn,
                         ResolveIn, SupplierIn, VoidIn)

OBJECTION_KINDS = {"shortage", "excess", "damage"}


# --- helpers ---------------------------------------------------------------
def challan_lines(conn, challan_id: int, receipt_id: int) -> list[ChallanLine]:
    data = db.get_challan(conn, challan_id)
    if not data:
        raise db.NotFound("challan not found", challan_id=challan_id)
    done = db.active_line_ids(conn, receipt_id)
    return [ChallanLine(line_id=l["id"], item=l["item"], ordered_qty=l["ordered_qty"],
                        challan_qty=l["challan_qty"], unit=l["unit"],
                        unit_price=l["unit_price"] or 0.0, received=l["id"] in done,
                        label=l["item_label"] or l["item"])
            for l in data["lines"]]


def _saved_payload(rl: ReceiptLine) -> dict:
    return {"line_id": rl.line_id, "item": rl.item, "label": rl.label or rl.item,
            "ordered_qty": rl.ordered_qty, "challan_qty": rl.challan_qty,
            "counted_qty": rl.counted_qty, "damaged_qty": rl.damaged_qty,
            "accepted_qty": rl.accepted_qty, "unit": rl.unit, "asked": rl.asked,
            "part_ship": rl.part_ship}


def _question_payload(conn, receipt_id: int, decision: Decision, transcript: str,
                      actor: str) -> dict:
    q = decision.question
    audit.append(conn, receipt_id, "question_raised", actor,
                 {"kind": q.kind, "line_id": q.line_id})
    return {"status": "question", "kind": q.kind, "prompt": q.prompt,
            "options": q.options, "line_id": q.line_id, "draft": q.draft,
            "transcript": transcript}


def _row_to_line(row: dict, label: str = "") -> ReceiptLine:
    return ReceiptLine(
        line_id=row["challan_line_id"], item=row["item"], ordered_qty=row["ordered_qty"],
        challan_qty=row["challan_qty"], counted_qty=row["counted_qty"],
        damaged_qty=row["damaged_qty"], accepted_qty=row["accepted_qty"], unit=row["unit"],
        asked=bool(row["asked"]), raw_transcript=row["raw_transcript"] or "",
        part_ship=None if row["part_ship"] is None else bool(row["part_ship"]), label=label)


# --- receiving -------------------------------------------------------------
def receipt_state(conn, receipt_id: int) -> dict:
    rec = db.get_receipt(conn, receipt_id)
    if rec is None:
        raise db.NotFound("receipt not found", receipt_id=receipt_id)
    data = db.get_challan(conn, rec["challan_id"])
    labels = {l["id"]: (l["item_label"] or l["item"]) for l in data["lines"]}
    lines = [_saved_payload(_row_to_line(r, labels.get(r["challan_line_id"], "")))
             for r in db.active_lines(conn, receipt_id)]
    return {"receipt": rec, "challan": data["challan"], "supplier": data["supplier"],
            "challan_lines": data["lines"], "lines": lines}


def start(conn, challan_id: int, actor: str) -> dict:
    rec, created = db.start_receipt(conn, challan_id, actor)
    state = receipt_state(conn, rec["id"])
    state["resumed"] = not created
    return state


def add_line(conn, receipt_id: int, req: LineIn, actor: str) -> dict:
    endpoint = f"line:{receipt_id}"
    cached = db.idem_get(conn, req.client_id, endpoint)
    if cached is not None:
        return cached

    rec = db.require_open(conn, receipt_id)
    texts = [req.transcript] + [a for a in req.alternatives if a != req.transcript]
    u = parse_utterance(req.transcript, texts)
    if u.is_done:
        return {"status": "done"}

    lines = challan_lines(conn, rec["challan_id"], receipt_id)
    amap = db.alias_map(conn)
    mr = match_utterance(u, lines, amap, forced_line_id=req.forced_line_id)

    # A human just told us which item this word means: remember it.
    learned = False
    if req.forced_line_id is not None and mr.line is not None and u.item_text:
        learned = db.learn_alias(conn, u.item_text, mr.line.item, receipt_id, actor)

    decision = decide(u, mr, confirm_all=req.confirm_all)
    if decision.needs_question:
        resp = _question_payload(conn, receipt_id, decision, req.transcript, actor)
        outcome, line_id = decision.question.kind, decision.question.line_id
    else:
        db.save_line(conn, receipt_id, decision.saved, req.ms_to_save, actor, req.client_id)
        resp = {"status": "saved", "line": _saved_payload(decision.saved)}
        outcome, line_id = "saved", decision.saved.line_id
    # What the engine heard, kept so real speech can be scored later (export_utterances).
    audit.append(conn, receipt_id, "utterance", actor, {
        "transcript": req.transcript[:300], "alternatives": [a[:300] for a in req.alternatives[:4]],
        "speech_lang": req.speech_lang, "outcome": outcome, "line_id": line_id,
        "forced": req.forced_line_id is not None})
    resp["learned_alias"] = learned
    resp["said_done"] = u.said_done
    db.idem_put(conn, req.client_id, endpoint, resp)
    return resp


def resolve(conn, receipt_id: int, req: ResolveIn, actor: str) -> dict:
    endpoint = f"resolve:{receipt_id}"
    cached = db.idem_get(conn, req.client_id, endpoint)
    if cached is not None:
        return cached

    rec = db.require_open(conn, receipt_id)
    lines = challan_lines(conn, rec["challan_id"], receipt_id)
    target = next((l for l in lines if l.line_id == req.line_id), None)
    if target is None:
        raise db.NotFound("that line is not on this challan", line_id=req.line_id)
    if target.received:
        raise db.Conflict("this line is already counted; use correct instead",
                          line_id=req.line_id)

    answered = set(req.answered)
    if req.recount:
        answered -= COUNT_DEPENDENT

    decision = decide_line(
        target, req.counted, req.damaged,
        damage_phrase=req.damage_phrase,
        damage_ambiguous=req.damage_ambiguous,
        damage_unknown=req.damage_unknown,
        spoken_unit=req.spoken_unit,
        answered=answered, raw=req.raw, part_ship=req.part_ship, confirm_all=req.confirm_all)

    if decision.needs_question:
        resp = _question_payload(conn, receipt_id, decision, req.raw, actor)
    else:
        rl = decision.saved
        rl.asked = True                      # a human answered at least one question
        db.save_line(conn, receipt_id, rl, req.ms_to_save, actor, req.client_id)
        resp = {"status": "saved", "line": _saved_payload(rl)}
    db.idem_put(conn, req.client_id, endpoint, resp)
    return resp


def correct(conn, receipt_id: int, req: CorrectIn, actor: str) -> dict:
    rec = db.require_open(conn, receipt_id)
    lines = challan_lines(conn, rec["challan_id"], receipt_id)
    target = next((l for l in lines if l.line_id == req.line_id), None)
    if target is None:
        raise db.NotFound("that line is not on this challan", line_id=req.line_id)
    if req.damaged > req.counted:
        raise db.DbError("damaged cannot be more than counted; if the damaged "
                         "units were extra, add them to the counted number")
    old = next((r for r in db.active_lines(conn, receipt_id)
                if r["challan_line_id"] == req.line_id), None)
    part_ship = None
    if old is not None and old["part_ship"] is not None:
        part_ship = bool(old["part_ship"])
    rl = build_resolved(target, req.counted, req.damaged,
                        raw=f"(corrected: {req.reason})", part_ship=part_ship)
    db.correct_line(conn, receipt_id, rl, req.reason, actor, req.ms_to_save)
    return {"status": "saved", "line": _saved_payload(rl)}


def void(conn, receipt_id: int, req: VoidIn, actor: str) -> dict:
    db.void_line(conn, receipt_id, req.line_id, req.reason, actor)
    return {"status": "voided", "line_id": req.line_id}


def uncounted(conn, receipt_id: int) -> list[dict]:
    rec = db.get_receipt(conn, receipt_id)
    data = db.get_challan(conn, rec["challan_id"])
    done = db.active_line_ids(conn, receipt_id)
    return [l for l in data["lines"] if l["id"] not in done]


def set_objection_reason(conn, receipt_id: int, reason: Optional[str], actor: str) -> dict:
    if db.get_receipt(conn, receipt_id) is None:
        raise db.NotFound("receipt not found", receipt_id=receipt_id)
    db.set_objection_reason(conn, receipt_id, (reason or "").strip() or None, actor)
    return build_result(conn, receipt_id)


def finalize(conn, receipt_id: int, req: FinalizeIn, actor: str) -> dict:
    rec = db.get_receipt(conn, receipt_id)
    if rec is None:
        raise db.NotFound("receipt not found", receipt_id=receipt_id)

    if rec["status"] == "open":
        missing = uncounted(conn, receipt_id)
        if missing and req.uncounted != "not_delivered":
            raise db.Conflict(
                "some items on the challan were never counted",
                uncounted=[{"line_id": l["id"], "label": l["item_label"] or l["item"],
                            "challan_qty": l["challan_qty"], "unit": l["unit"]} for l in missing])
        for l in missing:                       # an uncounted line is a shortage, not silence
            rl = ReceiptLine(
                line_id=l["id"], item=l["item"], ordered_qty=l["ordered_qty"],
                challan_qty=l["challan_qty"], counted_qty=0, damaged_qty=0, accepted_qty=0,
                unit=l["unit"], asked=True, raw_transcript="(marked not delivered at finish)",
                label=l["item_label"] or l["item"])
            db.save_line(conn, receipt_id, rl, None, actor)
        if req.reason is not None:
            db.set_objection_reason(conn, receipt_id, req.reason.strip() or None, actor)
        db.finalize(conn, receipt_id, actor)
    elif req.reason is not None:
        db.set_objection_reason(conn, receipt_id, req.reason.strip() or None, actor)
    return build_result(conn, receipt_id)


# --- the record ------------------------------------------------------------
def _due_date(sup: dict, challan: dict) -> dict:
    supplier = Supplier(
        name=sup["name"], category=sup["category"], activity=sup["activity"],
        udyam_no=sup["udyam_no"],
        reg_date=date.fromisoformat(sup["reg_date"]) if sup["reg_date"] else None)
    delivery = date.fromisoformat(challan["delivery_date"])
    agreed = date.fromisoformat(challan["agreed_due_date"]) if challan.get("agreed_due_date") else None
    due = working_due_date(supplier, delivery, agreed)
    return {"status": due.status, "protected": due.protected,
            "date": due.due_date.isoformat() if due.due_date else None,
            "basis": due.basis, "reasons": due.reasons or []}


def build_result(conn, receipt_id: int) -> dict:
    """Everything both sides need to check a receipt. Read-only."""
    state = receipt_state(conn, receipt_id)
    rec, challan, sup = state["receipt"], state["challan"], state["supplier"]
    labels = {l["id"]: (l["item_label"] or l["item"]) for l in state["challan_lines"]}
    rlines = [_row_to_line(r, labels.get(r["challan_line_id"], ""))
              for r in db.active_lines(conn, receipt_id)]
    summary = build_summary(rlines)
    due = _due_date(sup, challan)
    reason = rec.get("objection_reason") or ""
    obj = build_objection(summary, sup["name"], challan["challan_no"],
                          date.fromisoformat(challan["delivery_date"]), reason=reason)
    chain = audit.verify_receipt(conn, receipt_id)
    check_code = audit.finalize_code(conn, receipt_id)
    data_ok = True
    if rec["status"] == "final":
        sealed = [e["payload"].get("lines_digest") for e in audit.events_for(conn, receipt_id)
                  if e["kind"] == "receipt_finalized"]
        if sealed and sealed[-1] and sealed[-1] != db.lines_digest(conn, receipt_id):
            data_ok = False                       # quantities edited after the receipt was sealed
    has_objectable = any(d.kind in OBJECTION_KINDS for d in summary.discrepancies)
    result = {
        "status": rec["status"],
        "receipt_id": receipt_id,
        "grn_no": f"GRN-{receipt_id:05d}",
        "supplier": {"name": sup["name"], "category": sup["category"],
                     "activity": sup["activity"], "udyam_no": sup["udyam_no"]},
        "challan_no": challan["challan_no"], "po_no": challan.get("po_no"), "trade": challan.get("trade"),
        "vehicle_no": challan.get("vehicle_no"), "delivery_date": challan["delivery_date"],
        "received_by": rec.get("actor"), "started_at": rec.get("started_at"),
        "finalized_at": rec.get("finalized_at"),
        "receipt_lines": [_saved_payload(l) for l in rlines],
        "discrepancies": [{"line_id": d.line_id, "item": d.item,
                           "label": d.label or labels.get(d.line_id, d.item), "kind": d.kind,
                           "detail": d.detail} for d in summary.discrepancies],
        "lines_total": summary.total_lines, "lines_asked": summary.lines_asked,
        "uncounted": [{"line_id": l["id"], "label": l["item_label"] or l["item"]}
                      for l in uncounted(conn, receipt_id)] if rec["status"] == "open" else [],
        "due_date": due,
        "objection": {"draftable": obj.draftable, "needs_reason": has_objectable and not reason.strip(),
                      "note": obj.note, "body_text": obj.body_text,
                      "supplier_copy": obj.supplier_copy, "sent": obj.sent, "reason": obj.reason},
        "audit": {"chain_ok": chain["ok"] and data_ok, "events": chain["events"],
                  "check_code": check_code, "lines_match": data_ok},
    }
    result["note_text"] = note_text(result)
    return result


def note_text(r: dict) -> str:
    """Plain-text receipt note: pastes into WhatsApp or an email as it is."""
    out = [f"{r['grn_no']}  |  Challan {r['challan_no']}  |  {r['supplier']['name']}",
           f"Delivered {r['delivery_date']}" + (f"  |  Vehicle {r['vehicle_no']}" if r.get("vehicle_no") else ""),
           ""]
    for l in r["receipt_lines"]:
        dmg = f", {l['damaged_qty']} damaged" if l["damaged_qty"] else ""
        out.append(f"- {l['label']}: challan {l['challan_qty']}, received {l['counted_qty']}{dmg}, "
                   f"accepted {l['accepted_qty']} {l['unit']}")
    out.append("")
    if r["discrepancies"]:
        out.append("Discrepancies:")
        out += [f"  * {d['kind']}: {d['label']}: {d['detail']}" for d in r["discrepancies"]]
    else:
        out.append("No discrepancies. Full quantity accepted.")
    if r["due_date"]["status"] == "determined":
        out += ["", f"Payment due by {r['due_date']['date']} ({r['due_date']['basis']})."]
    if r["audit"].get("check_code"):
        out += ["", f"Record check code: {r['audit']['check_code'][:12]}"]
    return "\n".join(out)


# --- deliveries ------------------------------------------------------------
def create_supplier(conn, req: SupplierIn, actor: str) -> dict:
    data = req.model_dump()
    data["reg_date"] = req.reg_date.isoformat() if req.reg_date else None
    return db.create_supplier(conn, data, actor)


def create_challan(conn, req: ChallanIn, actor: str) -> dict:
    data = req.model_dump()
    data["delivery_date"] = req.delivery_date.isoformat()
    data["agreed_due_date"] = req.agreed_due_date.isoformat() if req.agreed_due_date else None
    return db.create_challan(conn, data, actor)


_CSV_COLUMNS = ["supplier", "challan_no", "delivery_date", "item", "unit",
                "ordered_qty", "challan_qty"]
MAX_CSV_BYTES = 1_000_000
MAX_CSV_ROWS = 2000


def import_csv(conn, text: str, actor: str) -> dict:
    """Create challans from a CSV. All rows are validated first; one bad row
    rejects the whole file, so a half-imported delivery can never happen."""
    if len(text.encode("utf-8")) > MAX_CSV_BYTES:
        raise db.DbError("CSV is larger than 1 MB")
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    fields = [f.strip().lower() for f in (reader.fieldnames or [])]
    missing = [c for c in _CSV_COLUMNS if c not in fields]
    if missing:
        raise db.DbError("CSV is missing columns: " + ", ".join(missing),
                         required=_CSV_COLUMNS)
    groups: dict[tuple, dict] = {}
    errors: list[dict] = []
    for n, raw in enumerate(reader, start=2):
        if n - 1 > MAX_CSV_ROWS:
            raise db.DbError(f"CSV has more than {MAX_CSV_ROWS} rows")
        if None in raw:                           # more cells than headers
            errors.append({"row": n, "error": "this row has more cells than the header has columns"})
            continue
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
        try:
            line = ChallanLineIn(
                item=row["item"], item_label=row.get("item_label") or None, unit=row["unit"],
                ordered_qty=int(row["ordered_qty"]), challan_qty=int(row["challan_qty"]),
                unit_price=float(row.get("unit_price") or 0))
            key = (row["supplier"].lower(), row["challan_no"], row["delivery_date"])
            g = groups.setdefault(key, {"supplier": row["supplier"], "challan_no": row["challan_no"],
                                        "delivery_date": row["delivery_date"],
                                        "po_no": row.get("po_no") or None,
                                        "vehicle_no": row.get("vehicle_no") or None,
                                        "trade": row.get("trade") or None, "lines": []})
            g["lines"].append(line)
        except (ValueError, KeyError) as e:
            errors.append({"row": n, "error": f"{type(e).__name__}: {e}"})
        except Exception as e:                    # pydantic ValidationError
            errors.append({"row": n, "error": str(e).splitlines()[0]})
    if errors:
        raise db.DbError("CSV has invalid rows; nothing was imported", errors=errors[:20])
    if not groups:
        raise db.DbError("CSV has no data rows")

    created = []
    for g in groups.values():
        sup = conn.execute("SELECT id FROM supplier WHERE lower(name)=?",
                           (g["supplier"].lower(),)).fetchone()
        sid = sup["id"] if sup else db.create_supplier(
            conn, {"name": g["supplier"], "category": "unknown", "activity": "unknown"}, actor)["id"]
        try:
            req = ChallanIn(supplier_id=sid, challan_no=g["challan_no"],
                            delivery_date=g["delivery_date"], po_no=g["po_no"],
                            vehicle_no=g["vehicle_no"], trade=g["trade"], lines=g["lines"])
        except Exception as e:
            raise db.DbError(f"challan {g['challan_no']}: {str(e).splitlines()[0]}")
        c = create_challan(conn, req, actor)
        created.append({"challan_id": c["challan"]["id"], "challan_no": g["challan_no"],
                        "lines": len(g["lines"])})
    return {"created": created}


# --- measurement -----------------------------------------------------------
def metrics(conn) -> dict:
    """Live numbers for the pitch. `corrections_of_clean_lines` is the closest
    real-world proxy for a wrong value saved without a question."""
    c = lambda sql, *a: conn.execute(sql, a).fetchone()[0]          # noqa: E731
    clean = c("SELECT COUNT(*) FROM receipt_line WHERE asked=0")
    events = [dict(r) for r in conn.execute(
        "SELECT kind, payload FROM event WHERE kind IN ('line_corrected','question_raised')")]
    import json as _json
    corrected_clean = 0
    corrections = 0
    by_kind: dict[str, int] = {}
    questions = 0
    for e in events:
        p = _json.loads(e["payload"])
        if e["kind"] == "line_corrected":
            corrections += 1
            if not p.get("before", {}).get("asked", True):
                corrected_clean += 1
        else:
            questions += 1
            by_kind[p.get("kind", "?")] = by_kind.get(p.get("kind", "?"), 0) + 1
    saved_events = c("SELECT COUNT(*) FROM event WHERE kind='line_saved'")
    avg = lambda asked: conn.execute(                                          # noqa: E731
        "SELECT AVG(ms_to_save) FROM receipt_line WHERE asked=? AND ms_to_save IS NOT NULL",
        (asked,)).fetchone()[0]
    receipts_final = c("SELECT COUNT(*) FROM receipt WHERE status='final'")
    return {
        "receipts_total": c("SELECT COUNT(*) FROM receipt"),
        "receipts_final": receipts_final,
        "lines_saved": saved_events,
        "lines_saved_clean": clean,
        "questions_raised": questions,
        "questions_by_kind": by_kind,
        "questions_per_receipt": round(questions / receipts_final, 2) if receipts_final else None,
        "corrections": corrections,
        "corrections_of_clean_lines": corrected_clean,
        "avg_ms_clean_line": round(avg(0)) if avg(0) is not None else None,
        "avg_ms_asked_line": round(avg(1)) if avg(1) is not None else None,
        "note": "ms values include speaking time. corrections_of_clean_lines counts "
                "lines saved without a question that a person later fixed.",
    }


# --- verification by the other side ------------------------------------------
def verify_code(conn, code: str) -> dict:
    """What a supplier may learn from a check code: that a sealed record exists and
    that it still matches. Deliberately minimal: no quantities, no names."""
    rid = audit.find_by_code(conn, code)
    if rid is None:
        return {"found": False}
    res = build_result(conn, rid)
    return {"found": True, "grn_no": res["grn_no"], "challan_no": res["challan_no"],
            "delivery_date": res["delivery_date"], "sealed_at": res["finalized_at"],
            "intact": res["audit"]["chain_ok"], "lines": res["lines_total"],
            "problems": len(res["discrepancies"])}


# --- field log: real speech, scored by the same harness ------------------------
def export_utterances(conn) -> dict:
    """Every spoken line with what a person finally confirmed, in the format
    scripts/measure.py reads. The truth for a line is its final counted values;
    `should_ask` is true when the line was questioned OR later corrected, so a
    line saved clean and then fixed shows up as a silent error when replayed.

    This is how real speech gets measured: use the app on a phone, then run
    `curl .../api/export/utterances.json > field.json` and
    `python scripts/measure.py --file field.json`."""
    import json as _json
    events = [dict(r) for r in conn.execute(
        "SELECT receipt_id, kind, actor, payload FROM event "
        "WHERE kind IN ('utterance','line_corrected') ORDER BY id")]
    corrected = set()
    last: dict[tuple, dict] = {}
    for e in events:
        p = _json.loads(e["payload"])
        if e["kind"] == "line_corrected":
            corrected.add((e["receipt_id"], p["challan_line_id"]))
        elif p.get("line_id") is not None and p.get("outcome") != "already_counted":
            last[(e["receipt_id"], p["line_id"])] = {**p, "actor": e["actor"]}

    challans: dict[str, list] = {}
    out = []
    for (rid, line_id), u in last.items():
        rec = db.get_receipt(conn, rid)
        final = next((r for r in db.active_lines(conn, rid) if r["challan_line_id"] == line_id), None)
        if rec is None or final is None:
            continue
        key = str(rec["challan_id"])
        if key not in challans:
            data = db.get_challan(conn, rec["challan_id"])
            challans[key] = [{"line_id": l["id"], "item": l["item"], "label": l["item_label"],
                              "ordered_qty": l["ordered_qty"], "challan_qty": l["challan_qty"],
                              "unit": l["unit"], "unit_price": l["unit_price"]} for l in data["lines"]]
        was_corrected = (rid, line_id) in corrected
        out.append({
            "speaker": u["actor"], "speech_lang": u.get("speech_lang"), "challan": key,
            "transcript": u["transcript"], "alternatives": [u["transcript"]] + u.get("alternatives", []),
            "expect_item": final["item"], "expect_counted": final["counted_qty"],
            "expect_damaged": final["damaged_qty"],
            "should_ask": bool(final["asked"]) or was_corrected,
            "why": "corrected later" if was_corrected else ("asked" if final["asked"] else "clean")})
    aliases = {a["alias_norm"]: a["canonical"] for a in
               conn.execute("SELECT alias_norm, canonical FROM item_alias")}
    return {"_note": "Field log. Truth = what a person finally confirmed.",
            "challans": challans, "aliases": aliases, "utterances": out}
