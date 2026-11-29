"""The kirana delivery: the official Small business track's own example is a
shopkeeper's voice tool, and stock inward from a distributor is exactly this flow."""

import pytest


def start(client, cid=3):
    return client.post("/api/receipt/start", json={"challan_id": cid}).json()["receipt"]["id"]


def say(client, rid, text, **kw):
    r = client.post(f"/api/receipt/{rid}/line", json={"transcript": text, **kw})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("text,item,count", [
    ("atta bees bori", "atta", 20), ("आटा बीस बोरी", "atta", 20), ("ata bees bori", "atta", 20),
    ("tel das carton", "oil", 10), ("तेल दस डिब्बे", "oil", 10),
    ("sabun chhe dabbe", "soap", 6), ("साबुन छह डिब्बे", "soap", 6)])
def test_clean_kirana_lines_save_without_a_question(client, text, item, count):
    r = say(client, start(client), text)
    assert r["status"] == "saved" and r["line"]["item"] == item and r["line"]["counted_qty"] == count
    assert r["line"]["asked"] is False


def test_a_short_challan_asks_part_shipment_or_short(client):
    q = say(client, start(client), "biscuit das carton")
    assert q["kind"] == "confirm_part_ship"


def test_sugar_is_a_known_item_but_not_on_this_challan(client):
    q = say(client, start(client), "chini das bori")
    assert q["kind"] == "which_item" and "not on this challan" in q["prompt"]


def test_a_wholesale_distributor_gets_no_msmed_payment_date(client):
    """Distributors to kirana stores are traders; the delayed-payment rules do not cover them."""
    rid = start(client)
    res = client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"}).json()
    assert res["due_date"]["status"] == "not_determined"
    assert any("trader" in r for r in res["due_date"]["reasons"])


# ---- dictation tools and speech engines add punctuation, including the Devanagari danda ----
from app.parse.utterance import parse_utterance  # noqa: E402


@pytest.mark.parametrize("text,item,qty,damaged,unit", [
    ("Cement, 98 bag. Do phate hue.", "cement", 98, 2, "bag"),
    ("atta bees bori।", "atta", 20, None, "bag"),
    ("आटा बीस बोरी।", "आटा", 20, None, "bag"),
    ("Tel dus carton, do phate hue!", "tel", 10, 2, "box"),
    ("sabun, chhe dabbe.", "sabun", 6, None, "box"),
    ("तेल दस डिब्बे॥", "तेल", 10, None, "box"),
])
def test_punctuation_never_changes_what_was_said(text, item, qty, damaged, unit):
    u = parse_utterance(text)
    assert (u.item_text, u.qty, u.damaged, u.unit) == (item, qty, damaged, unit)


def test_a_sentence_ending_danda_still_saves_the_line(client):
    r = say(client, start(client), "आटा बीस बोरी।")
    assert r["status"] == "saved" and r["line"]["item"] == "atta" and r["line"]["counted_qty"] == 20
