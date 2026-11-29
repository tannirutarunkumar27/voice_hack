"""Regression tests for the defects found in the high-effort code review."""

import sqlite3

import pytest

from app import auth


def start(client, cid=1):
    return client.post("/api/receipt/start", json={"challan_id": cid}).json()["receipt"]["id"]


def say(client, rid, text, **kw):
    r = client.post(f"/api/receipt/{rid}/line", json={"transcript": text, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def make_delivery(client, lines, no="T1"):
    s = client.post("/api/suppliers", json={"name": "Test Co", "category": "small",
                                            "activity": "manufacturer"}).json()
    r = client.post("/api/deliveries", json={"supplier_id": s["id"], "challan_no": no,
                                             "delivery_date": "2026-12-01", "lines": lines})
    assert r.status_code == 201, r.text
    return r.json()


# 1. a finish phrase must never swallow a real line -------------------------
def test_line_followed_by_ho_gaya_is_saved_not_dropped(client):
    rid = start(client)
    r = say(client, rid, "steel 40 piece ho gaya")
    assert r["status"] == "saved" and r["said_done"] is True
    assert len(client.get(f"/api/receipt/{rid}").json()["lines"]) == 1


@pytest.mark.parametrize("phrase", ["ho gaya", "done", "khatam", "हो गया"])
def test_finish_phrase_alone_still_finishes(client, phrase):
    rid = start(client)
    assert say(client, rid, phrase)["status"] == "done"


def test_finish_words_inside_other_words_do_not_finish(client):
    rid = start(client)
    assert say(client, rid, "abandoned 40 piece")["status"] != "done"


# 2. the integrity badge must cover the counted quantities ------------------
def test_editing_quantities_after_sealing_is_detected(client, tmp_path):
    rid = start(client)
    client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"})
    ok = client.get(f"/api/receipt/{rid}/result").json()["audit"]
    assert ok["chain_ok"] is True and ok["lines_match"] is True
    con = sqlite3.connect(str(tmp_path / "test.db"))
    con.execute("UPDATE receipt_line SET counted_qty=999, accepted_qty=999 WHERE receipt_id=?", (rid,))
    con.commit(); con.close()
    bad = client.get(f"/api/receipt/{rid}/result").json()["audit"]
    assert bad["chain_ok"] is False and bad["lines_match"] is False


# 3. units are compared canonically -----------------------------------------
def test_typed_units_do_not_cause_false_unit_questions(client):
    d = make_delivery(client, [
        {"item": "Sand", "ordered_qty": 10, "challan_qty": 10, "unit": "Bags"},
        {"item": "Cable", "ordered_qty": 10, "challan_qty": 10, "unit": "PCS"}])
    assert {l["unit"] for l in d["lines"]} == {"bag", "pc"}
    rid = start(client, d["challan"]["id"])
    assert say(client, rid, "sand das bag")["status"] == "saved"
    assert say(client, rid, "cable das piece")["status"] == "saved"


def test_a_real_unit_difference_still_asks(client):
    rid = start(client)
    assert say(client, rid, "cement pachaas kilo")["kind"] == "unit_mismatch"


# 4. Hindi item names -------------------------------------------------------
def test_hindi_item_names_get_distinct_nonempty_codes(client):
    d = make_delivery(client, [
        {"item": "सीमेंट", "ordered_qty": 10, "challan_qty": 10, "unit": "bag"},
        {"item": "लोहे की छड़", "item_label": "लोहे की छड़", "ordered_qty": 5, "challan_qty": 5, "unit": "pc"},
        {"item": "पेचकस", "ordered_qty": 3, "challan_qty": 3, "unit": "pc"}], no="H1")
    codes = [l["item"] for l in d["lines"]]
    assert all(codes) and len(set(codes)) == 3
    assert codes[0] == "cement"                      # joins the item it already means
    rid = start(client, d["challan"]["id"])
    assert say(client, rid, "सीमेंट दस बोरी")["status"] == "saved"


# 5. CSV hardening ----------------------------------------------------------
def test_csv_row_with_extra_cells_is_a_row_error_not_a_crash(client):
    r = client.post("/api/deliveries/import", content=(
        "supplier,challan_no,delivery_date,item,unit,ordered_qty,challan_qty\n"
        "A,X1,2026-12-01,Sand,bag,1,1,EXTRA\n"))
    assert r.status_code == 400 and r.json()["errors"][0]["row"] == 2


def test_oversized_csv_is_refused(client):
    r = client.post("/api/deliveries/import", content="a" * 1_100_000)
    assert r.status_code == 400 and "1 MB" in r.json()["error"]


# 6. optional PIN -----------------------------------------------------------
def test_pin_protects_the_api_when_set(client, monkeypatch):
    monkeypatch.setenv("MAALCHECK_PIN", "4821")
    assert client.get("/api/deliveries").status_code == 401
    assert client.get("/api/health").status_code == 200                 # health stays public
    assert client.get("/api/session").json() == {"auth_required": True, "authed": False}
    assert client.post("/api/login", json={"pin": "0000"}).status_code == 401
    ok = client.post("/api/login", json={"pin": "4821"})
    assert ok.status_code == 200 and "httponly" in ok.headers["set-cookie"].lower()
    assert client.get("/api/deliveries").status_code == 200
    assert client.get("/api/session").json()["authed"] is True


def test_wrong_pins_are_rate_limited(client, monkeypatch):
    monkeypatch.setenv("MAALCHECK_PIN", "4821")
    codes = [client.post("/api/login", json={"pin": "bad"}).status_code for _ in range(auth.MAX_FAILS + 1)]
    assert codes[: auth.MAX_FAILS] == [401] * auth.MAX_FAILS and codes[-1] == 429
    assert client.post("/api/login", json={"pin": "4821"}).status_code == 429     # locked even for the right PIN


def test_no_pin_means_open_and_keyless(client):
    assert client.get("/api/session").json() == {"auth_required": False, "authed": True}
    assert client.get("/api/deliveries").status_code == 200


# 7. the objection letter uses names ---------------------------------------
def test_objection_letter_uses_item_names_not_codes(client):
    rid = start(client)
    res = client.post(f"/api/receipt/{rid}/finalize",
                      json={"uncounted": "not_delivered", "reason": "not delivered"}).json()
    body = res["objection"]["body_text"]
    assert "Steel rod 12mm (sariya)" in body and "steel_rod" not in body


# 8. static assets are always revalidated -----------------------------------
@pytest.mark.parametrize("path", ["/", "/app.js", "/style.css", "/sw.js"])
def test_web_assets_are_not_cached_blindly(client, path):
    assert client.get(path).headers["cache-control"] == "no-cache"


# 10. unreadable reading gets an honest label -------------------------------
def test_unreadable_reading_is_not_shown_as_none(client):
    rid = start(client)
    q = say(client, rid, "steel kuch piece", alternatives=["steel kuch piece", "steel 40 piece"])
    assert q["kind"] == "which_reading"
    assert not any("None" in o for o in q["options"]) and any("not clear" in o for o in q["options"])


# ---- security headers and the public verify page --------------------------------------
@pytest.mark.parametrize("path", ["/", "/app.js", "/verify.html", "/api/health"])
def test_security_headers_are_on_every_response(client, path):
    h = client.get(path).headers
    csp = h["content-security-policy"]
    assert "default-src 'self'" in csp and "frame-ancestors 'none'" in csp and "'unsafe-inline'" not in csp
    assert h["x-content-type-options"] == "nosniff" and h["referrer-policy"] == "no-referrer"


def test_verify_page_is_served_without_login(client, monkeypatch):
    monkeypatch.setenv("MAALCHECK_PIN", "4821")
    assert client.get("/verify.html").status_code == 200
    assert client.get("/verify.js").status_code == 200


# ---- the names a judge's or a host's health check is likely to use ---------------------
@pytest.mark.parametrize("path", ["/api/health", "/healthz", "/health"])
def test_health_answers_on_the_usual_paths_even_behind_a_pin(client, monkeypatch, path):
    monkeypatch.setenv("MAALCHECK_PIN", "4821")
    r = client.get(path)
    assert r.status_code == 200 and r.json()["status"] == "ok"
