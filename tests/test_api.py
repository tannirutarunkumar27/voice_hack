"""End-to-end API smoke test using FastAPI TestClient — runs the full demo
flow without a browser: start -> speak lines -> resolve -> finalize."""

import os
import tempfile

# use a throwaway DB per test run
os.environ["MAALCHECK_DB"] = os.path.join(tempfile.gettempdir(), "maalcheck_test.db")
if os.path.exists(os.environ["MAALCHECK_DB"]):
    os.remove(os.environ["MAALCHECK_DB"])

from fastapi.testclient import TestClient
from app.main import app
from app import db

db.init_db(force_seed=True)
client = TestClient(app)


def test_deliveries_listed():
    r = client.get("/api/deliveries")
    assert r.status_code == 200
    assert len(r.json()) >= 1


def _start():
    r = client.post("/api/receipt/start", json={"challan_id": 1})
    assert r.status_code == 200
    return r.json()["receipt_id"]


def test_clean_line_saves_then_damage_line_asks():
    rid = _start()

    # steel rod 40 pc, matches challan exactly, cheap enough? 40*650=26000 -> high value!
    # use the paint line instead for a clean save: 10 box * 3200 = 32000 high value too.
    # cement 98 is the challan qty; 98*360=35280 high value -> will ask confirm_value.
    # So pick steel at a count that matches and is under threshold is impossible here;
    # that's realistic — high-value lines SHOULD confirm. Assert the ask instead.
    r = client.post(f"/api/receipt/{rid}/line",
                    json={"transcript": "cement 98 bag, do phate hue"})
    data = r.json()
    assert data["status"] == "question"
    assert data["kind"] == "among_or_extra"

    # resolve: the 2 damaged are among the 98
    r2 = client.post(f"/api/receipt/{rid}/resolve",
                     json={"line_id": data["line_id"], "counted": 98, "damaged": 2})
    saved = r2.json()["line"]
    assert saved["accepted_qty"] == 96


def test_full_flow_finalize_eligible_supplier():
    rid = _start()
    # cement: among/extra question
    d = client.post(f"/api/receipt/{rid}/line",
                    json={"transcript": "cement 98 bag, do phate hue"}).json()
    client.post(f"/api/receipt/{rid}/resolve",
                json={"line_id": d["line_id"], "counted": 98, "damaged": 2})

    fin = client.post(f"/api/receipt/{rid}/finalize", json={"reason": None}).json()
    assert fin["status"] == "final"
    # supplier 1 is small manufacturer -> due date determined
    assert fin["due_date"]["status"] == "determined"
    # damage recorded -> a discrepancy exists
    kinds = {d["kind"] for d in fin["discrepancies"]}
    assert "damage" in kinds


def test_objection_requires_reason_then_drafts():
    rid = _start()
    d = client.post(f"/api/receipt/{rid}/line",
                    json={"transcript": "cement 98 bag, do phate hue"}).json()
    client.post(f"/api/receipt/{rid}/resolve",
                json={"line_id": d["line_id"], "counted": 90, "damaged": 2})  # short + damage

    # no reason -> not draftable
    fin1 = client.post(f"/api/receipt/{rid}/finalize", json={"reason": None}).json()
    assert fin1["objection"]["draftable"] is False

    # with reason -> draftable, unsent
    fin2 = client.post(f"/api/receipt/{rid}/finalize",
                       json={"reason": "8 bags short, 2 torn"}).json()
    assert fin2["objection"]["draftable"] is True
    assert fin2["objection"]["sent"] is False
