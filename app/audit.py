"""
Append-only, hash-chained audit log.

Every state change to a receipt (started, line saved, corrected, voided,
finalized, objection drafted, alias learned) is written as an event. Each event
stores the hash of the previous one, so editing or deleting any past row breaks
every hash after it and `verify()` reports exactly where.

What this gives, honestly:
  * tamper-EVIDENT, not tamper-proof. Someone with write access to the database
    file could rebuild the whole chain. Publishing the head hash somewhere the
    database owner cannot edit (a printed receipt, a message to the supplier)
    is what closes that gap, so `head()` is exposed and printed on the receipt.
  * SQLite triggers (see db.SCHEMA) also refuse UPDATE and DELETE on the table,
    so ordinary application bugs cannot rewrite history.

This is not a statutory audit trail. The Companies (Accounts) Rules audit-trail
requirement applies to books of account in accounting software; a receiving tool
that feeds Tally is probably outside it (unconfirmed). The log is good practice,
not a compliance claim.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Optional

GENESIS = "0" * 64


def canonical(obj: Any) -> str:
    """Stable JSON: sorted keys, no spaces, UTF-8 as-is."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _hash(prev: str, ts: str, receipt_id: Optional[int], kind: str,
          actor: str, payload: str) -> str:
    material = "|".join([prev, ts, "" if receipt_id is None else str(receipt_id),
                         kind, actor, payload])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def head(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT row_hash FROM event ORDER BY id DESC LIMIT 1").fetchone()
    return row[0] if row else GENESIS


def append(conn: sqlite3.Connection, receipt_id: Optional[int], kind: str,
           actor: str, payload: dict, ts: Optional[str] = None) -> dict:
    """Append one event. Call inside the caller's transaction so the previous
    hash read and the insert are atomic."""
    ts = ts or now_iso()
    body = canonical(payload)
    prev = head(conn)
    row_hash = _hash(prev, ts, receipt_id, kind, actor, body)
    cur = conn.execute(
        "INSERT INTO event (ts, receipt_id, kind, actor, payload, prev_hash, row_hash) "
        "VALUES (?,?,?,?,?,?,?)",
        (ts, receipt_id, kind, actor, body, prev, row_hash))
    return {"id": cur.lastrowid, "ts": ts, "kind": kind, "row_hash": row_hash,
            "prev_hash": prev}


def verify(conn: sqlite3.Connection) -> dict:
    """Recompute the whole chain. Returns {ok, events, broken_at, head}."""
    prev = GENESIS
    n = 0
    for r in conn.execute(
            "SELECT id, ts, receipt_id, kind, actor, payload, prev_hash, row_hash "
            "FROM event ORDER BY id"):
        n += 1
        expect = _hash(prev, r["ts"], r["receipt_id"], r["kind"], r["actor"], r["payload"])
        if r["prev_hash"] != prev or r["row_hash"] != expect:
            return {"ok": False, "events": n, "broken_at": r["id"], "head": prev}
        prev = r["row_hash"]
    return {"ok": True, "events": n, "broken_at": None, "head": prev}


def events_for(conn: sqlite3.Connection, receipt_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT id, ts, kind, actor, payload, row_hash FROM event "
        "WHERE receipt_id=? ORDER BY id", (receipt_id,)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["payload"] = json.loads(d["payload"])
        out.append(d)
    return out
