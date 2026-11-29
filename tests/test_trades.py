"""A delivery knows what kind of shop it is for, so the screen can be painted for it:
a kirana looks like a kirana, a pipe shop like a hardware shop."""

import pytest

from app.parse.aliases import derive_trade


def start(client, cid):
    return client.post("/api/receipt/start", json={"challan_id": cid}).json()["receipt"]["id"]


def make(client, items, no="T1", **extra):
    s = client.post("/api/suppliers", json={"name": "Test Co"}).json()
    lines = [{"item": i, "ordered_qty": 5, "challan_qty": 5, "unit": "pc"} for i in items]
    return client.post("/api/deliveries", json={"supplier_id": s["id"], "challan_no": no,
                       "delivery_date": "2026-12-01", "lines": lines, **extra})


@pytest.mark.parametrize("items,trade", [
    (["atta", "oil", "soap"], "kirana"), (["pipe", "wire", "tiles"], "hardware"),
    (["cement", "steel_rod", "sand"], "building"), (["cement", "steel_rod", "paint"], "building"),
    (["atta", "pipe"], "kirana"),                     # a tie goes to the first
    ([], "general"), (["nothing_known"], "general"),
])
def test_the_trade_is_worked_out_from_the_items(items, trade):
    assert derive_trade(items) == trade


def test_seeded_deliveries_carry_their_shop_type(client):
    by_no = {d["challan_no"]: d["trade"] for d in client.get("/api/deliveries").json()}
    assert by_no == {"CH-2026-0481": "building", "CH-2026-0512": "hardware", "CH-2026-0533": "kirana"}


def test_the_receipt_and_the_result_carry_it_too(client):
    rid = start(client, 3)
    assert client.get(f"/api/receipt/{rid}").json()["challan"]["trade"] == "kirana"
    assert client.get(f"/api/receipt/{rid}/result").json()["trade"] == "kirana"


def test_a_new_delivery_is_classified_from_its_items(client):
    assert make(client, ["Atta", "Tel", "Sabun"]).json()["challan"]["trade"] == "kirana"
    assert make(client, ["PVC pipe", "wire"], no="T2").json()["challan"]["trade"] == "hardware"


def test_hindi_item_names_classify_the_same_way(client):
    assert make(client, ["आटा", "तेल"]).json()["challan"]["trade"] == "kirana"


def test_an_explicit_shop_type_wins_and_a_bad_one_is_refused(client):
    assert make(client, ["Atta"], trade="hardware").json()["challan"]["trade"] == "hardware"
    assert make(client, ["Atta"], no="T3", trade="spaceship").status_code == 422


def test_csv_import_takes_an_optional_trade_column(client):
    head = "supplier,challan_no,delivery_date,item,unit,ordered_qty,challan_qty"
    ok = client.post("/api/deliveries/import", content=f"{head},trade\nA Co,C-1,2026-12-02,Sand,bag,5,5,kirana\n")
    assert ok.status_code == 201
    auto = client.post("/api/deliveries/import", content=f"{head}\nA Co,C-2,2026-12-02,Atta,bag,5,5\n")
    assert auto.status_code == 201
    by_no = {d["challan_no"]: d["trade"] for d in client.get("/api/deliveries").json()}
    assert by_no["C-1"] == "kirana" and by_no["C-2"] == "kirana"
    bad = client.post("/api/deliveries/import", content=f"{head},trade\nA Co,C-3,2026-12-02,Sand,bag,5,5,castle\n")
    assert bad.status_code == 400
