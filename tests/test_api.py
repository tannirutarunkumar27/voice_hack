"""End-to-end API tests against a throwaway database per test: the whole
receiving flow, the audit log, imports, exports and the safety rules."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("MAALCHECK_DB", str(tmp_path / "test.db"))
    db.init_db(force_seed=True)
    return TestClient(app)


def start(client, challan_id=1):
    r = client.post("/api/receipt/start", json={"challan_id": challan_id})
    assert r.status_code == 200, r.text
    return r.json()["receipt"]["id"]


def say(client, rid, text, **kw):
    r = client.post(f"/api/receipt/{rid}/line", json={"transcript": text, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def answer(client, rid, q, kind_answered=None, **over):
    """Answer a question the way the web app does: echo the draft, add the answer."""
    d = dict(q["draft"])
    answered = list(d.get("answered", [])) + [kind_answered or q["kind"]]
    body = {"line_id": d["line_id"], "counted": d.get("counted"), "damaged": d.get("damaged") or 0,
            "answered": answered, "damage_ambiguous": d.get("damage_ambiguous", False),
            "damage_unknown": d.get("damage_unknown", False),
            "damage_phrase": d.get("damage_phrase"), "part_ship": d.get("part_ship"),
            "spoken_unit": d.get("spoken_unit"), "raw": d.get("raw", "")}
    body.update(over)
    r = client.post(f"/api/receipt/{rid}/resolve", json=body)
    assert r.status_code == 200, r.text
    return r.json()


# --- basics ----------------------------------------------------------------
def test_health_and_deliveries(client):
    h = client.get("/api/health").json()
    assert h["status"] == "ok" and h["audit_chain_ok"] is True
    d = client.get("/api/deliveries").json()
    assert len(d) == 2 and d[0]["line_count"] >= 2


def test_validation_rejects_bad_numbers(client):
    r = client.post("/api/suppliers", json={"name": "X", "category": "huge"})
    assert r.status_code == 422
    r = client.post("/api/deliveries", json={
        "supplier_id": 1, "challan_no": "N1", "delivery_date": "2026-12-01",
        "lines": [{"item": "x", "ordered_qty": -5, "challan_qty": 1, "unit": "bag"}]})
    assert r.status_code == 422


# --- the demo flow, with chained questions ---------------------------------
def test_demo_flow_chained_questions(client):
    rid = start(client)
    q = say(client, rid, "cement 98 bag, do phate hue")
    assert q["status"] == "question" and q["kind"] == "among_or_extra"

    q2 = answer(client, rid, q)            # among the 98
    # 98 matches the challan, but the challan is short of the order (100): ask
    assert q2["status"] == "question" and q2["kind"] == "confirm_part_ship"

    done = answer(client, rid, q2, part_ship=True)
    assert done["status"] == "saved"
    assert done["line"]["counted_qty"] == 98 and done["line"]["accepted_qty"] == 96
    assert done["line"]["asked"] is True


def test_no_comma_damage_count_is_not_the_main_count(client):
    """Speech engines emit no commas: '98 bag do phate' must read damaged=2."""
    rid = start(client)
    q = say(client, rid, "cement 98 bag do phate hue")
    assert q["kind"] == "among_or_extra"
    assert q["draft"]["counted"] == 98 and q["draft"]["damaged"] == 2


def test_clean_line_saves_silently(client):
    rid = start(client)
    r = say(client, rid, "steel 40 piece")
    assert r["status"] == "saved" and r["line"]["asked"] is False


def test_damage_word_without_count_asks_instead_of_saving_zero(client):
    rid = start(client)
    q = say(client, rid, "steel 40 piece phate hue")
    assert q["status"] == "question" and q["kind"] == "damage_count"


def test_unit_mismatch_asks(client):
    rid = start(client)
    q = say(client, rid, "cement pachaas kilo")
    assert q["status"] == "question" and q["kind"] == "unit_mismatch"


def test_ambiguous_number_readings_ask(client):
    rid = start(client)
    q = say(client, rid, "steel 40 piece", alternatives=["steel 40 piece", "steel 14 piece"])
    assert q["status"] == "question" and q["kind"] == "which_reading"
    assert len(q["options"]) == 2


def test_which_item_keeps_the_spoken_count_and_learns_the_word(client):
    rid = start(client)
    q = say(client, rid, "lohe wala 40 piece")
    assert q["kind"] == "which_item"
    steel_line = 2
    r = say(client, rid, "lohe wala 40 piece", forced_line_id=steel_line)
    assert r["status"] == "saved" and r["line"]["counted_qty"] == 40   # count not re-asked
    assert r["learned_alias"] is True
    aliases = [a["alias"] for i in client.get("/api/items").json()
               if i["canonical"] == "steel_rod" for a in i["aliases"]]
    assert "lohe" in aliases          # filler word "wala" is dropped


def test_already_counted_line_asks_to_correct(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    q = say(client, rid, "steel 40 piece")
    assert q["kind"] == "already_counted"


# --- idempotency -----------------------------------------------------------
def test_same_client_id_does_not_double_save(client):
    rid = start(client)
    a = say(client, rid, "steel 40 piece", client_id="abc-1")
    b = say(client, rid, "steel 40 piece", client_id="abc-1")
    assert a == b
    assert len(client.get(f"/api/receipt/{rid}").json()["lines"]) == 1


# --- correct / void --------------------------------------------------------
def test_correct_keeps_history_and_audit(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    r = client.post(f"/api/receipt/{rid}/correct",
                    json={"line_id": 2, "counted": 38, "damaged": 0, "reason": "recounted"})
    assert r.status_code == 200 and r.json()["line"]["counted_qty"] == 38
    lines = client.get(f"/api/receipt/{rid}").json()["lines"]
    assert len(lines) == 1 and lines[0]["counted_qty"] == 38
    kinds = [e["kind"] for e in client.get(f"/api/receipt/{rid}/audit").json()["events"]]
    assert "line_corrected" in kinds
    assert client.get("/api/audit/verify").json()["ok"] is True


def test_void_reopens_the_line(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    assert client.post(f"/api/receipt/{rid}/void",
                       json={"line_id": 2, "reason": "wrong item"}).status_code == 200
    assert say(client, rid, "steel 40 piece")["status"] == "saved"


# --- finishing -------------------------------------------------------------
def test_finish_with_uncounted_items_is_refused_then_recorded_as_shortage(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    r = client.post(f"/api/receipt/{rid}/finalize", json={})
    assert r.status_code == 409 and len(r.json()["uncounted"]) == 2

    r = client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"})
    assert r.status_code == 200
    kinds = {d["kind"] for d in r.json()["discrepancies"]}
    assert "shortage" in kinds


def test_final_receipt_is_immutable_and_cannot_be_received_twice(client):
    rid = start(client)
    for t in ("steel 40 piece", "paint das box"):
        say(client, rid, t)
    q = say(client, rid, "cement 98 bag")
    assert q["kind"] == "confirm_part_ship"
    answer(client, rid, q, part_ship=True)
    assert client.post(f"/api/receipt/{rid}/finalize", json={}).status_code == 200
    # lines locked
    assert client.post(f"/api/receipt/{rid}/line", json={"transcript": "steel 40 piece"}).status_code == 409
    # the same challan cannot be received again
    assert client.post("/api/receipt/start", json={"challan_id": 1}).status_code == 409
    # finalising again is harmless
    assert client.post(f"/api/receipt/{rid}/finalize", json={}).status_code == 200


def test_part_shipment_rejected_becomes_objectable_shortage(client):
    rid = start(client)
    q = say(client, rid, "cement 98 bag")
    r = answer(client, rid, q, part_ship=False)
    assert r["status"] == "saved" and r["line"]["part_ship"] is False
    res = client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"}).json()
    assert any(d["kind"] == "shortage" and d["item"] == "cement" for d in res["discrepancies"])
    assert all(d["label"] for d in res["discrepancies"])                # readable names, not codes
    assert "steel_rod" not in res["note_text"] and "Steel rod" in res["note_text"]
    assert res["objection"]["needs_reason"] is True and res["objection"]["draftable"] is False
    res = client.post(f"/api/receipt/{rid}/objection", json={"reason": "supplier short-supplied"}).json()
    assert res["objection"]["draftable"] is True and res["objection"]["sent"] is False


def test_due_date_withheld_for_wholesale_trader(client):
    rid = start(client, challan_id=2)
    q = say(client, rid, "tiles saath box")
    answer(client, rid, q)                                   # high-value confirm
    res = client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"}).json()
    assert res["due_date"]["status"] == "not_determined" and res["due_date"]["date"] is None


def test_due_date_and_note_for_eligible_supplier(client):
    rid = start(client)
    res = client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"}).json()
    assert res["due_date"]["status"] == "determined"
    assert res["grn_no"] == f"GRN-{rid:05d}" and "Record check code" in res["note_text"]


# --- audit log -------------------------------------------------------------
def test_audit_log_refuses_edits_and_detects_tampering(client, tmp_path):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    path = str(tmp_path / "test.db")
    con = sqlite3.connect(path)
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        con.execute("UPDATE event SET actor='mallory' WHERE id=1")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        con.execute("DELETE FROM event WHERE id=1")
    # someone who drops the trigger and rewrites history is still caught
    con.execute("DROP TRIGGER event_no_update")
    con.execute("UPDATE event SET payload='{\"x\":1}' WHERE id=2")
    con.commit()
    con.close()
    v = client.get("/api/audit/verify").json()
    assert v["ok"] is False and v["broken_at"] == 2
    assert client.get("/api/health").json()["audit_chain_ok"] is False


# --- deliveries, suppliers, import ----------------------------------------
def test_create_supplier_and_delivery_then_receive_it(client):
    s = client.post("/api/suppliers", json={"name": "Ravi Traders", "category": "small",
                                            "activity": "manufacturer"}).json()
    body = {"supplier_id": s["id"], "challan_no": "R-77", "delivery_date": "2026-12-01",
            "lines": [{"item": "Cement", "ordered_qty": 20, "challan_qty": 20, "unit": "bag",
                       "unit_price": 300}]}
    r = client.post("/api/deliveries", json=body)
    assert r.status_code == 201
    cid = r.json()["challan"]["id"]
    assert client.post("/api/deliveries", json=body).status_code == 409      # duplicate challan no.
    rid = start(client, cid)
    assert say(client, rid, "cement bees bori")["status"] == "saved"


CSV_OK = ("supplier,challan_no,delivery_date,item,unit,ordered_qty,challan_qty,unit_price\n"
          "Ravi Traders,C-1,2026-12-02,Cement,bag,10,10,300\n"
          "Ravi Traders,C-1,2026-12-02,Sand,bag,5,5,100\n")


def test_csv_import_creates_one_challan_with_lines(client):
    r = client.post("/api/deliveries/import", content=CSV_OK)
    assert r.status_code == 201 and r.json()["created"][0]["lines"] == 2
    assert any(c["challan_no"] == "C-1" for c in client.get("/api/deliveries").json())


def test_csv_import_is_all_or_nothing(client):
    bad = CSV_OK + "Ravi Traders,C-2,2026-12-02,Tiles,box,abc,5,1\n"
    before = len(client.get("/api/deliveries").json())
    r = client.post("/api/deliveries/import", content=bad)
    assert r.status_code == 400 and r.json()["errors"]
    assert len(client.get("/api/deliveries").json()) == before


def test_csv_import_missing_columns(client):
    r = client.post("/api/deliveries/import", content="supplier,item\nA,B\n")
    assert r.status_code == 400 and "missing columns" in r.json()["error"]


# --- export ----------------------------------------------------------------
def test_csv_export_neutralises_formulas(client):
    s = client.post("/api/suppliers", json={"name": "=HYPERLINK(\"x\")"}).json()
    body = {"supplier_id": s["id"], "challan_no": "X-1", "delivery_date": "2026-12-01",
            "lines": [{"item": "Pipe", "ordered_qty": 1, "challan_qty": 1, "unit": "pc"}]}
    cid = client.post("/api/deliveries", json=body).json()["challan"]["id"]
    rid = start(client, cid)
    say(client, rid, "pipe ek piece")
    client.post(f"/api/receipt/{rid}/finalize", json={})
    csv_text = client.get(f"/api/receipt/{rid}/export.csv").text
    assert "'=HYPERLINK" in csv_text and ",=HYPERLINK" not in csv_text
    assert csv_text.splitlines()[0].startswith("grn_no,challan_no")


# --- metrics ---------------------------------------------------------------
def test_metrics_count_questions_and_corrections_of_clean_lines(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")                                   # clean
    say(client, rid, "paint das box")                                    # clean
    say(client, rid, "cement 98 bag")                                    # question
    client.post(f"/api/receipt/{rid}/correct", json={"line_id": 2, "counted": 39, "damaged": 0})
    m = client.get("/api/metrics").json()
    assert m["questions_raised"] >= 1
    assert m["corrections_of_clean_lines"] == 1
    assert m["lines_saved_clean"] == 2
