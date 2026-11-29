"""
SQLite storage: schema, migrations, seed loader and low-level queries.

Rules:
  * Every write happens inside `tx()` (BEGIN IMMEDIATE), so the audit event, the
    row change and the idempotency record commit or roll back together.
  * The `event` table is append-only: triggers abort UPDATE and DELETE.
  * No secret keys, no external services.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

from app import audit
from app.parse.aliases import ALIASES, alias_key, derive_trade, normalize
from app.parse.utterance import canonical_unit

ROOT = Path(__file__).resolve().parent.parent
SEED_PATH = ROOT / "seed" / "orders.json"


def db_path() -> str:
    return os.environ.get("MAALCHECK_DB", str(ROOT / "maalcheck.db"))


class DbError(Exception):
    """Base for errors the API turns into HTTP responses."""
    status = 400

    def __init__(self, message: str, **extra):
        super().__init__(message)
        self.message = message
        self.extra = extra


class NotFound(DbError):
    status = 404


class Conflict(DbError):
    status = 409


SCHEMA = """
CREATE TABLE IF NOT EXISTS supplier (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL DEFAULT 'unknown',
  activity TEXT NOT NULL DEFAULT 'unknown', udyam_no TEXT, reg_date TEXT
);
CREATE TABLE IF NOT EXISTS item (
  canonical TEXT PRIMARY KEY, label TEXT NOT NULL, default_unit TEXT
);
CREATE TABLE IF NOT EXISTS item_alias (
  alias_norm TEXT PRIMARY KEY, canonical TEXT NOT NULL REFERENCES item(canonical),
  source TEXT NOT NULL DEFAULT 'seed', uses INTEGER NOT NULL DEFAULT 0, created_at TEXT
);
CREATE TABLE IF NOT EXISTS challan (
  id INTEGER PRIMARY KEY, po_id INTEGER, supplier_id INTEGER REFERENCES supplier(id),
  challan_no TEXT NOT NULL, delivery_date TEXT NOT NULL, agreed_due_date TEXT
);
CREATE TABLE IF NOT EXISTS challan_line (
  id INTEGER PRIMARY KEY, challan_id INTEGER NOT NULL REFERENCES challan(id),
  item TEXT NOT NULL, item_label TEXT, ordered_qty INTEGER NOT NULL,
  challan_qty INTEGER NOT NULL, unit TEXT NOT NULL, unit_price REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS receipt (
  id INTEGER PRIMARY KEY AUTOINCREMENT, challan_id INTEGER NOT NULL REFERENCES challan(id),
  status TEXT NOT NULL DEFAULT 'open', started_at TEXT, finalized_at TEXT
);
CREATE TABLE IF NOT EXISTS receipt_line (
  id INTEGER PRIMARY KEY AUTOINCREMENT, receipt_id INTEGER NOT NULL REFERENCES receipt(id),
  challan_line_id INTEGER NOT NULL, item TEXT, ordered_qty INTEGER, challan_qty INTEGER,
  counted_qty INTEGER, damaged_qty INTEGER, accepted_qty INTEGER, unit TEXT,
  asked INTEGER, raw_transcript TEXT, ms_to_save INTEGER
);
CREATE TABLE IF NOT EXISTS event (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, receipt_id INTEGER,
  kind TEXT NOT NULL, actor TEXT NOT NULL, payload TEXT NOT NULL,
  prev_hash TEXT NOT NULL, row_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS idempotency (
  key TEXT PRIMARY KEY, endpoint TEXT NOT NULL, response TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS event_no_update BEFORE UPDATE ON event
BEGIN SELECT RAISE(ABORT, 'event log is append-only'); END;
CREATE TRIGGER IF NOT EXISTS event_no_delete BEFORE DELETE ON event
BEGIN SELECT RAISE(ABORT, 'event log is append-only'); END;
"""

# Columns added after the first release: (table, column, definition)
_MIGRATIONS = [
    ("challan", "po_no", "TEXT"),
    ("challan", "vehicle_no", "TEXT"),
    ("challan", "trade", "TEXT"),
    ("receipt", "actor", "TEXT"),
    ("receipt", "objection_reason", "TEXT"),
    ("receipt_line", "status", "TEXT NOT NULL DEFAULT 'active'"),
    ("receipt_line", "part_ship", "INTEGER"),
    ("receipt_line", "client_id", "TEXT"),
    ("receipt_line", "voided_reason", "TEXT"),
    ("receipt_line", "supersedes", "INTEGER"),
    ("receipt_line", "created_at", "TEXT"),
]

_INDEXES = """
CREATE UNIQUE INDEX IF NOT EXISTS ux_receipt_line_active
  ON receipt_line(receipt_id, challan_line_id) WHERE status='active';
CREATE UNIQUE INDEX IF NOT EXISTS ux_challan_supplier_no
  ON challan(supplier_id, challan_no);
CREATE INDEX IF NOT EXISTS ix_event_receipt ON event(receipt_id);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path(), timeout=15, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def read() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def tx() -> Iterator[sqlite3.Connection]:
    """One write transaction. Commits on success, rolls back on any exception."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        yield conn
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}


def init_db(force_seed: bool = False) -> None:
    Path(db_path()).parent.mkdir(parents=True, exist_ok=True)
    conn = connect()
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA)
        for table, col, ddl in _MIGRATIONS:
            if col not in _columns(conn, table):
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
        conn.executescript(_INDEXES)
    finally:
        conn.close()
    with tx() as c:
        n = c.execute("SELECT COUNT(*) AS n FROM challan").fetchone()["n"]
        if n == 0 or force_seed:
            _seed(c)
        _seed_items(c)
        prune_idempotency(c)


def _seed_items(conn: sqlite3.Connection) -> None:
    """Built-in aliases become catalogue rows so they can be listed and extended."""
    for canon, variants in ALIASES.items():
        conn.execute("INSERT OR IGNORE INTO item (canonical, label, default_unit) VALUES (?,?,?)",
                     (canon, canon.replace("_", " ").title(), None))
        for v in variants + [canon]:
            conn.execute(
                "INSERT OR IGNORE INTO item_alias (alias_norm, canonical, source, created_at) "
                "VALUES (?,?,?,?)", (normalize(v), canon, "seed", audit.now_iso()))


def _seed(conn: sqlite3.Connection) -> None:
    data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    po_supplier = {po["id"]: po["supplier_id"] for po in data["purchase_orders"]}
    po_agreed = {po["id"]: po.get("agreed_due_date") for po in data["purchase_orders"]}
    for s in data["suppliers"]:
        conn.execute("INSERT OR REPLACE INTO supplier (id,name,category,activity,udyam_no,reg_date) "
                     "VALUES (?,?,?,?,?,?)",
                     (s["id"], s["name"], s["category"], s["activity"],
                      s.get("udyam_no"), s.get("reg_date")))
    for ch in data["challans"]:
        conn.execute("INSERT OR REPLACE INTO challan (id,po_id,supplier_id,challan_no,"
                     "delivery_date,agreed_due_date) VALUES (?,?,?,?,?,?)",
                     (ch["id"], ch["po_id"], po_supplier.get(ch["po_id"]), ch["challan_no"],
                      ch["delivery_date"], po_agreed.get(ch["po_id"])))
        conn.execute("UPDATE challan SET trade=? WHERE id=?",
                     (ch.get("trade") or derive_trade([l["item"] for l in ch["lines"]]), ch["id"]))
        for ln in ch["lines"]:
            conn.execute("INSERT OR IGNORE INTO item (canonical,label,default_unit) VALUES (?,?,?)",
                         (ln["item"], ln["item_label"], ln["unit"]))
            conn.execute("INSERT OR REPLACE INTO challan_line (id,challan_id,item,item_label,"
                         "ordered_qty,challan_qty,unit,unit_price) VALUES (?,?,?,?,?,?,?,?)",
                         (ln["id"], ch["id"], ln["item"], ln["item_label"], ln["ordered_qty"],
                          ln["challan_qty"], ln["unit"], ln["unit_price"]))


# --- suppliers -------------------------------------------------------------
def list_suppliers(conn) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT * FROM supplier ORDER BY name")]


def get_supplier(conn, supplier_id: int) -> Optional[dict]:
    r = conn.execute("SELECT * FROM supplier WHERE id=?", (supplier_id,)).fetchone()
    return dict(r) if r else None


def create_supplier(conn, data: dict, actor: str) -> dict:
    cur = conn.execute(
        "INSERT INTO supplier (name,category,activity,udyam_no,reg_date) VALUES (?,?,?,?,?)",
        (data["name"], data["category"], data["activity"], data.get("udyam_no"),
         data.get("reg_date")))
    sid = cur.lastrowid
    audit.append(conn, None, "supplier_created", actor, {"supplier_id": sid, "name": data["name"]})
    return get_supplier(conn, sid)


# --- items and aliases -----------------------------------------------------
def slugify(text: str) -> str:
    """A stable item code. Latin text is slugged as is; Devanagari is romanised
    first; anything still empty gets a short hash, so a code is never ''."""
    text = (text or "").strip()
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    if not s:
        s = normalize(text)                      # romanises Devanagari
    if not s and text:
        s = "item_" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]
    return s[:40]


def item_code(conn, text: str) -> str:
    """The code for an item name typed on a delivery: an existing item if the
    name (or a known spelling of it, in either script) already means one."""
    known = alias_key(text, alias_map(conn))
    return known or slugify(text)


def list_items(conn) -> list[dict]:
    items = {r["canonical"]: {**dict(r), "aliases": []}
             for r in conn.execute("SELECT * FROM item ORDER BY label")}
    for r in conn.execute("SELECT alias_norm, canonical, source, uses FROM item_alias "
                          "ORDER BY source, alias_norm"):
        if r["canonical"] in items:
            items[r["canonical"]]["aliases"].append(
                {"alias": r["alias_norm"], "source": r["source"], "uses": r["uses"]})
    return list(items.values())


def ensure_item(conn, canonical: str, label: Optional[str], unit: Optional[str]) -> None:
    conn.execute("INSERT OR IGNORE INTO item (canonical,label,default_unit) VALUES (?,?,?)",
                 (canonical, label or canonical.replace("_", " ").title(), unit))
    conn.execute("INSERT OR IGNORE INTO item_alias (alias_norm,canonical,source,created_at) "
                 "VALUES (?,?,?,?)", (normalize(canonical), canonical, "seed", audit.now_iso()))


def upsert_item(conn, canonical: str, label: str, unit: Optional[str],
                aliases: list[str], actor: str) -> dict:
    ensure_item(conn, canonical, label, unit)
    conn.execute("UPDATE item SET label=?, default_unit=COALESCE(?, default_unit) WHERE canonical=?",
                 (label, unit, canonical))
    added = []
    for a in aliases:
        n = normalize(a)
        if len(n) < 2:
            continue
        row = conn.execute("SELECT canonical FROM item_alias WHERE alias_norm=?", (n,)).fetchone()
        if row and row["canonical"] != canonical:
            raise Conflict(f"'{a}' already means '{row['canonical']}'", alias=a)
        if not row:
            conn.execute("INSERT INTO item_alias (alias_norm,canonical,source,created_at) "
                         "VALUES (?,?,?,?)", (n, canonical, "manual", audit.now_iso()))
            added.append(n)
    audit.append(conn, None, "item_saved", actor,
                 {"item": canonical, "label": label, "aliases_added": added})
    return next(i for i in list_items(conn) if i["canonical"] == canonical)


def remove_alias(conn, alias: str, actor: str) -> None:
    """Forget a word a person taught the app. Built-in (seed) words stay."""
    n = normalize(alias)
    row = conn.execute("SELECT canonical, source FROM item_alias WHERE alias_norm=?", (n,)).fetchone()
    if row is None:
        raise NotFound("no such word", alias=alias)
    if row["source"] == "seed":
        raise Conflict("built-in words cannot be removed", alias=alias)
    conn.execute("DELETE FROM item_alias WHERE alias_norm=?", (n,))
    audit.append(conn, None, "alias_removed", actor, {"alias": n, "item": row["canonical"]})


def alias_map(conn) -> dict[str, str]:
    return {r["alias_norm"]: r["canonical"]
            for r in conn.execute("SELECT alias_norm, canonical FROM item_alias")}


def learn_alias(conn, spoken: str, canonical: str, receipt_id: Optional[int], actor: str) -> bool:
    """Remember a word a human just confirmed. Never overrides an existing meaning."""
    n = normalize(spoken or "")
    if len(n) < 3 or len(n) > 30:
        return False
    row = conn.execute("SELECT canonical FROM item_alias WHERE alias_norm=?", (n,)).fetchone()
    if row:
        if row["canonical"] == canonical:
            conn.execute("UPDATE item_alias SET uses = uses + 1 WHERE alias_norm=?", (n,))
        return False
    conn.execute("INSERT INTO item_alias (alias_norm,canonical,source,uses,created_at) "
                 "VALUES (?,?,?,?,?)", (n, canonical, "learned", 1, audit.now_iso()))
    audit.append(conn, receipt_id, "alias_learned", actor, {"alias": n, "item": canonical})
    return True


# --- challans --------------------------------------------------------------
def list_challans(conn) -> list[dict]:
    rows = conn.execute(
        """SELECT c.id, c.challan_no, c.delivery_date, c.supplier_id, c.po_no, c.trade,
                  s.name AS supplier_name,
                  (SELECT COUNT(*) FROM challan_line l WHERE l.challan_id = c.id) AS line_count,
                  (SELECT r.id FROM receipt r WHERE r.challan_id = c.id ORDER BY r.id DESC LIMIT 1)
                      AS receipt_id,
                  (SELECT r.status FROM receipt r WHERE r.challan_id = c.id ORDER BY r.id DESC LIMIT 1)
                      AS receipt_status
           FROM challan c JOIN supplier s ON s.id = c.supplier_id
           ORDER BY c.delivery_date DESC, c.id DESC""").fetchall()
    items: dict[int, list[str]] = {}
    for r in conn.execute("SELECT challan_id, item FROM challan_line ORDER BY id"):
        items.setdefault(r["challan_id"], []).append(r["item"])
    out = [dict(r) for r in rows]
    for row in out:                       # an older row without a stored trade is worked out from its items
        row["trade"] = row.get("trade") or derive_trade(items.get(row["id"], []))
    return out


def get_challan(conn, challan_id: int) -> Optional[dict]:
    ch = conn.execute("SELECT * FROM challan WHERE id=?", (challan_id,)).fetchone()
    if ch is None:
        return None
    sup = conn.execute("SELECT * FROM supplier WHERE id=?", (ch["supplier_id"],)).fetchone()
    lines = conn.execute("SELECT * FROM challan_line WHERE challan_id=? ORDER BY id",
                         (challan_id,)).fetchall()
    challan = dict(ch)
    challan["trade"] = challan.get("trade") or derive_trade([l["item"] for l in lines])
    return {"challan": challan, "supplier": dict(sup) if sup else None,
            "lines": [dict(l) for l in lines]}


def create_challan(conn, data: dict, actor: str) -> dict:
    if get_supplier(conn, data["supplier_id"]) is None:
        raise NotFound("supplier not found", supplier_id=data["supplier_id"])
    dup = conn.execute("SELECT id FROM challan WHERE supplier_id=? AND challan_no=?",
                       (data["supplier_id"], data["challan_no"])).fetchone()
    if dup:
        raise Conflict(f"challan {data['challan_no']} already exists for this supplier",
                       challan_id=dup["id"])
    cur = conn.execute(
        "INSERT INTO challan (supplier_id,challan_no,delivery_date,agreed_due_date,po_no,vehicle_no) "
        "VALUES (?,?,?,?,?,?)",
        (data["supplier_id"], data["challan_no"], data["delivery_date"],
         data.get("agreed_due_date"), data.get("po_no"), data.get("vehicle_no")))
    cid = cur.lastrowid
    codes: list[str] = []
    for ln in data["lines"]:
        canonical = item_code(conn, ln["item"])
        codes.append(canonical)
        unit = canonical_unit(ln["unit"]) or ln["unit"]
        ensure_item(conn, canonical, ln.get("item_label") or ln["item"], unit)
        label = ln.get("item_label") or conn.execute(
            "SELECT label FROM item WHERE canonical=?", (canonical,)).fetchone()["label"]
        conn.execute(
            "INSERT INTO challan_line (challan_id,item,item_label,ordered_qty,challan_qty,unit,unit_price) "
            "VALUES (?,?,?,?,?,?,?)",
            (cid, canonical, label, ln["ordered_qty"], ln["challan_qty"], unit,
             ln.get("unit_price", 0.0)))
    conn.execute("UPDATE challan SET trade=? WHERE id=?", (data.get("trade") or derive_trade(codes), cid))
    audit.append(conn, None, "challan_created", actor,
                 {"challan_id": cid, "challan_no": data["challan_no"], "lines": len(data["lines"])})
    return get_challan(conn, cid)


# --- receipts --------------------------------------------------------------
def get_receipt(conn, receipt_id: int) -> Optional[dict]:
    r = conn.execute("SELECT * FROM receipt WHERE id=?", (receipt_id,)).fetchone()
    return dict(r) if r else None


def require_open(conn, receipt_id: int) -> dict:
    rec = get_receipt(conn, receipt_id)
    if rec is None:
        raise NotFound("receipt not found", receipt_id=receipt_id)
    if rec["status"] != "open":
        raise Conflict("this receipt is final and cannot be changed", receipt_id=receipt_id)
    return rec


def start_receipt(conn, challan_id: int, actor: str) -> tuple[dict, bool]:
    """Open a receipt, or resume the open one. A challan that was already
    received is refused rather than silently received twice."""
    if get_challan(conn, challan_id) is None:
        raise NotFound("challan not found", challan_id=challan_id)
    last = conn.execute("SELECT * FROM receipt WHERE challan_id=? ORDER BY id DESC LIMIT 1",
                        (challan_id,)).fetchone()
    if last is not None:
        if last["status"] == "open":
            return dict(last), False
        raise Conflict("this challan has already been received", receipt_id=last["id"])
    cur = conn.execute("INSERT INTO receipt (challan_id,status,started_at,actor) VALUES (?,?,?,?)",
                       (challan_id, "open", audit.now_iso(), actor))
    rid = cur.lastrowid
    audit.append(conn, rid, "receipt_started", actor, {"challan_id": challan_id})
    return get_receipt(conn, rid), True


def active_lines(conn, receipt_id: int) -> list[dict]:
    return [dict(r) for r in conn.execute(
        "SELECT * FROM receipt_line WHERE receipt_id=? AND status='active' ORDER BY id",
        (receipt_id,))]


def active_line_ids(conn, receipt_id: int) -> set[int]:
    return {r["challan_line_id"] for r in active_lines(conn, receipt_id)}


def _line_payload(rl) -> dict:
    return {"challan_line_id": rl.line_id, "item": rl.item, "counted": rl.counted_qty,
            "damaged": rl.damaged_qty, "accepted": rl.accepted_qty,
            "asked": bool(rl.asked), "part_ship": rl.part_ship}


def _insert_line(conn, receipt_id: int, rl, ms: Optional[int], client_id: Optional[str],
                 supersedes: Optional[int] = None) -> int:
    try:
        cur = conn.execute(
            """INSERT INTO receipt_line
               (receipt_id, challan_line_id, item, ordered_qty, challan_qty, counted_qty,
                damaged_qty, accepted_qty, unit, asked, raw_transcript, ms_to_save,
                part_ship, status, client_id, supersedes, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?,?)""",
            (receipt_id, rl.line_id, rl.item, rl.ordered_qty, rl.challan_qty, rl.counted_qty,
             rl.damaged_qty, rl.accepted_qty, rl.unit, 1 if rl.asked else 0,
             (rl.raw_transcript or "")[:500], ms,
             None if rl.part_ship is None else int(rl.part_ship),
             client_id, supersedes, audit.now_iso()))
    except sqlite3.IntegrityError as e:
        raise Conflict("this line is already counted", line_id=rl.line_id) from e
    return cur.lastrowid


def save_line(conn, receipt_id: int, rl, ms: Optional[int], actor: str,
              client_id: Optional[str] = None) -> int:
    require_open(conn, receipt_id)
    row_id = _insert_line(conn, receipt_id, rl, ms, client_id)
    audit.append(conn, receipt_id, "line_saved", actor,
                 {**_line_payload(rl), "row": row_id, "raw": (rl.raw_transcript or "")[:200],
                  "ms": ms})
    return row_id


def correct_line(conn, receipt_id: int, rl, reason: str, actor: str,
                 ms: Optional[int] = None) -> int:
    """Replace an active line. The old row is kept (status 'void') and the audit
    event records before and after, so history is never lost."""
    require_open(conn, receipt_id)
    old = conn.execute("SELECT * FROM receipt_line WHERE receipt_id=? AND challan_line_id=? "
                       "AND status='active'", (receipt_id, rl.line_id)).fetchone()
    if old is None:
        raise NotFound("that line has not been counted yet", line_id=rl.line_id)
    conn.execute("UPDATE receipt_line SET status='void', voided_reason=? WHERE id=?",
                 (reason, old["id"]))
    new_id = _insert_line(conn, receipt_id, rl, ms, None, supersedes=old["id"])
    audit.append(conn, receipt_id, "line_corrected", actor, {
        "challan_line_id": rl.line_id, "reason": reason,
        "before": {"counted": old["counted_qty"], "damaged": old["damaged_qty"],
                   "accepted": old["accepted_qty"], "asked": bool(old["asked"])},
        "after": _line_payload(rl)})
    return new_id


def void_line(conn, receipt_id: int, challan_line_id: int, reason: str, actor: str) -> None:
    require_open(conn, receipt_id)
    old = conn.execute("SELECT * FROM receipt_line WHERE receipt_id=? AND challan_line_id=? "
                       "AND status='active'", (receipt_id, challan_line_id)).fetchone()
    if old is None:
        raise NotFound("that line has not been counted yet", line_id=challan_line_id)
    conn.execute("UPDATE receipt_line SET status='void', voided_reason=? WHERE id=?",
                 (reason, old["id"]))
    audit.append(conn, receipt_id, "line_voided", actor, {
        "challan_line_id": challan_line_id, "reason": reason,
        "before": {"counted": old["counted_qty"], "damaged": old["damaged_qty"]}})


def set_objection_reason(conn, receipt_id: int, reason: Optional[str], actor: str) -> None:
    conn.execute("UPDATE receipt SET objection_reason=? WHERE id=?", (reason, receipt_id))
    audit.append(conn, receipt_id, "objection_reason_set", actor, {"reason": reason or ""})


def lines_digest(conn, receipt_id: int) -> str:
    """Fingerprint of the counted quantities. Sealed into the finalize event so an
    edit to receipt_line after the fact no longer matches the signed chain."""
    rows = [{"line": r["challan_line_id"], "counted": r["counted_qty"], "damaged": r["damaged_qty"],
             "accepted": r["accepted_qty"], "part_ship": r["part_ship"]}
            for r in active_lines(conn, receipt_id)]
    rows.sort(key=lambda r: r["line"])
    return hashlib.sha256(audit.canonical(rows).encode("utf-8")).hexdigest()


def finalize(conn, receipt_id: int, actor: str) -> bool:
    """Lock the receipt. Returns False if it was already final (idempotent)."""
    rec = get_receipt(conn, receipt_id)
    if rec is None:
        raise NotFound("receipt not found", receipt_id=receipt_id)
    if rec["status"] == "final":
        return False
    lines = active_lines(conn, receipt_id)
    conn.execute("UPDATE receipt SET status='final', finalized_at=? WHERE id=?",
                 (audit.now_iso(), receipt_id))
    audit.append(conn, receipt_id, "receipt_finalized", actor,
                 {"lines": len(lines), "lines_digest": lines_digest(conn, receipt_id)})
    return True


# --- idempotency -----------------------------------------------------------
def idem_get(conn, key: Optional[str], endpoint: str) -> Optional[dict]:
    if not key:
        return None
    r = conn.execute("SELECT endpoint, response FROM idempotency WHERE key=?", (key,)).fetchone()
    if r is None:
        return None
    if r["endpoint"] != endpoint:
        raise Conflict("that idempotency key was used for a different request")
    return json.loads(r["response"])


IDEM_KEEP_DAYS = 7


def idem_put(conn, key: Optional[str], endpoint: str, response: dict) -> None:
    if key:
        conn.execute("INSERT OR IGNORE INTO idempotency (key,endpoint,response,created_at) "
                     "VALUES (?,?,?,?)", (key, endpoint, json.dumps(response), audit.now_iso()))
        if random.random() < 0.02:                 # keep the table from growing for ever
            prune_idempotency(conn)


def prune_idempotency(conn, days: int = IDEM_KEEP_DAYS) -> int:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat(timespec="milliseconds")
    return conn.execute("DELETE FROM idempotency WHERE created_at < ?", (cutoff,)).rowcount
