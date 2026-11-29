"""Second review round: stable check code, per-receipt integrity, field log,
alias management, pruning, and an exhaustive check of the number grammar."""

import importlib.util
import sqlite3
from pathlib import Path

import pytest

from app import db
from app.parse.numbers import parse_number, to_hindi_words

ROOT = Path(__file__).resolve().parent.parent


def start(client, cid=1):
    return client.post("/api/receipt/start", json={"challan_id": cid}).json()["receipt"]["id"]


def say(client, rid, text, **kw):
    r = client.post(f"/api/receipt/{rid}/line", json={"transcript": text, **kw})
    assert r.status_code == 200, r.text
    return r.json()


def seal(client, rid):
    return client.post(f"/api/receipt/{rid}/finalize", json={"uncounted": "not_delivered"}).json()


# ---- the grammar, over its whole range ------------------------------------------
def test_every_number_up_to_99999_round_trips_through_hindi_words():
    bad = [n for n in range(100_000) if parse_number(to_hindi_words(n)).value != n]
    assert bad == []


def _english(n):
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    if n < 20:
        return ones[n]
    if n < 100:
        return tens[n // 10] + ("" if n % 10 == 0 else " " + ones[n % 10])
    head = ones[n // 100] + " hundred"
    return head if n % 100 == 0 else head + " " + _english(n % 100)


def test_every_english_number_up_to_999_is_read():
    bad = [n for n in range(1000) if parse_number(_english(n)).value != n]
    assert bad == []


def test_hindi_word_for_the_demo_number():
    assert to_hindi_words(98) == "अट्ठानवे"
    assert to_hindi_words(150) == "एक सौ पचास"
    assert to_hindi_words(None) == "" and to_hindi_words(100_000) == ""


# ---- a question shows the heard number in words too -------------------------------
def test_question_draft_carries_the_number_in_words(client):
    rid = start(client)
    q = say(client, rid, "cement 98 bag do phate hue")
    assert q["draft"]["counted_words"] == "अट्ठानवे"


# ---- stable, checkable record code -------------------------------------------------
def test_check_code_does_not_change_when_other_receipts_change(client):
    a = start(client, 1)
    sealed = seal(client, a)
    code = sealed["audit"]["check_code"]
    assert code and f"Record check code: {code[:12]}" in sealed["note_text"]
    b = start(client, 2)                                   # unrelated activity moves the log head
    say(client, b, "tiles saath box")
    assert client.get(f"/api/receipt/{a}/result").json()["audit"]["check_code"] == code


def test_open_receipt_has_no_check_code(client):
    rid = start(client)
    assert client.get(f"/api/receipt/{rid}/result").json()["audit"]["check_code"] is None


def test_the_other_side_can_verify_a_code_and_learns_little(client, monkeypatch):
    rid = start(client)
    code = seal(client, rid)["audit"]["check_code"]
    monkeypatch.setenv("MAALCHECK_PIN", "4821")            # the supplier has no PIN
    r = client.get(f"/api/verify/{code[:12]}").json()
    assert r["found"] is True and r["intact"] is True and r["challan_no"] == "CH-2026-0481"
    assert not {"supplier", "receipt_lines", "discrepancies", "quantities"} & set(r)
    assert client.get("/api/verify/deadbeefdeadbeef").json() == {"found": False}
    assert client.get("/api/verify/abc").json() == {"found": False}          # too short to guess


def test_verification_reports_a_tampered_record(client, tmp_path):
    rid = start(client)
    code = seal(client, rid)["audit"]["check_code"]
    con = sqlite3.connect(str(tmp_path / "test.db"))
    con.execute("UPDATE receipt_line SET counted_qty=999 WHERE receipt_id=?", (rid,))
    con.commit(); con.close()
    assert client.get(f"/api/verify/{code[:12]}").json()["intact"] is False


def test_tampering_with_one_receipt_does_not_flag_another(client, tmp_path):
    a, b = start(client, 1), start(client, 2)
    say(client, a, "steel 40 piece"); say(client, b, "pipe pachees piece")
    con = sqlite3.connect(str(tmp_path / "test.db"))
    con.execute("DROP TRIGGER event_no_update")
    con.execute("UPDATE event SET payload='{\"x\":1}' WHERE receipt_id=? AND kind='line_saved'", (b,))
    con.commit(); con.close()
    assert client.get(f"/api/receipt/{b}/result").json()["audit"]["chain_ok"] is False
    assert client.get(f"/api/receipt/{a}/result").json()["audit"]["chain_ok"] is True
    assert client.get("/api/audit/verify").json()["ok"] is False


# ---- field log scored by the harness --------------------------------------------------
def _measure():
    spec = importlib.util.spec_from_file_location("measure_mod", ROOT / "scripts" / "measure.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_field_log_turns_a_corrected_clean_line_into_a_silent_error(client):
    rid = start(client)
    say(client, rid, "steel 40 piece", speech_lang="hi-IN",
        alternatives=["steel 40 piece", "steel forty piece"])               # saved clean
    client.post(f"/api/receipt/{rid}/correct", json={"line_id": 2, "counted": 38, "damaged": 0})
    q = say(client, rid, "cement 98 bag do phate hue", speech_lang="en-IN")  # asked, then answered
    client.post(f"/api/receipt/{rid}/resolve", json={
        "line_id": 1, "counted": 98, "damaged": 2, "damage_ambiguous": False,
        "answered": ["among_or_extra", "confirm_part_ship"], "part_ship": True})

    log = client.get("/api/export/utterances.json").json()
    by = {u["transcript"]: u for u in log["utterances"]}
    steel = by["steel 40 piece"]
    assert steel["expect_counted"] == 38 and steel["should_ask"] is True and steel["speech_lang"] == "hi-IN"
    assert by["cement 98 bag do phate hue"]["expect_damaged"] == 2

    out = _measure().run(log, None)
    verdicts = {r["transcript"]: r["verdict"] for r in out["rows"]}
    assert verdicts["steel 40 piece"] == "SILENT ERROR"          # saved clean, a person later fixed it
    assert verdicts["cement 98 bag do phate hue"] == "asked"
    assert out["silent_errors"] == 1


def test_field_log_does_not_include_already_counted_retries(client):
    rid = start(client)
    say(client, rid, "steel 40 piece")
    say(client, rid, "steel 41 piece")                            # "already counted" question
    log = client.get("/api/export/utterances.json").json()
    assert [u["transcript"] for u in log["utterances"]] == ["steel 40 piece"]


# ---- learned words can be removed ------------------------------------------------------
def test_a_learned_alias_can_be_removed_but_a_builtin_one_cannot(client):
    rid = start(client)
    say(client, rid, "lohe wala 40 piece", forced_line_id=2)                # teaches 'lohe'
    assert client.delete("/api/aliases/lohe").status_code == 200
    assert client.delete("/api/aliases/lohe").status_code == 404
    assert client.delete("/api/aliases/sariya").status_code == 409          # built in
    rid2 = start(client, 2)
    assert say(client, rid2, "lohe das piece")["kind"] == "which_item"      # no longer understood


# ---- housekeeping ------------------------------------------------------------------------
def test_old_idempotency_keys_are_pruned(client, tmp_path):
    con = sqlite3.connect(str(tmp_path / "test.db"))
    con.execute("INSERT INTO idempotency VALUES ('old','x','{}','2020-01-01T00:00:00.000+00:00')")
    con.execute("INSERT INTO idempotency VALUES ('new','x','{}',?)", (db.audit.now_iso(),))
    con.commit(); con.close()
    with db.tx() as conn:
        assert db.prune_idempotency(conn) == 1
    con = sqlite3.connect(str(tmp_path / "test.db"))
    assert [r[0] for r in con.execute("SELECT key FROM idempotency")] == ["new"]


def test_health_does_not_walk_the_log(client):
    assert set(client.get("/api/health").json()) == {"status", "version", "audit_events"}


# ---- opt-in "confirm every count" -------------------------------------------------------
def test_confirm_every_count_is_off_by_default(client):
    rid = start(client)
    assert say(client, rid, "steel 40 piece")["status"] == "saved"


def test_confirm_every_count_reads_a_clean_line_back_once(client):
    rid = start(client)
    q = say(client, rid, "steel 40 piece", confirm_all=True)
    assert q["status"] == "question" and q["kind"] == "confirm_all"
    assert q["draft"]["counted"] == 40 and q["draft"]["counted_words"] == "चालीस"
    assert client.get(f"/api/receipt/{rid}").json()["lines"] == []            # nothing saved yet
    body = {"line_id": q["line_id"], "counted": 40, "damaged": 0, "confirm_all": True,
            "answered": q["draft"]["answered"] + ["confirm_all"]}
    done = client.post(f"/api/receipt/{rid}/resolve", json=body).json()
    assert done["status"] == "saved" and done["line"]["asked"] is True        # and it asked only once


def test_confirm_every_count_does_not_skip_the_other_questions(client):
    rid = start(client)
    q = say(client, rid, "cement 98 bag", confirm_all=True)
    assert q["kind"] == "confirm_part_ship"                                   # the real doubt comes first
