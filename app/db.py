"""
SQLite storage: schema, seed loader, and a thin repository.

The reference catalogue (suppliers / POs / challans) is seeded from
seed/orders.json on first run. Receipts and receipt lines are written by the
app. No secret keys, no external services.
"""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = os.environ.get("MAALCHECK_DB", str(Path(__file__).resolve().parent.parent / "maalcheck.db"))
SEED_PATH = Path(__file__).resolve().parent.parent / "seed" / "orders.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS supplier (
  id INTEGER PRIMARY KEY, name TEXT, category TEXT, activity TEXT,
  udyam_no TEXT, reg_date TEXT
);
CREATE TABLE IF NOT EXISTS challan (
  id INTEGER PRIMARY KEY, po_id INTEGER, supplier_id INTEGER,
  challan_no TEXT, delivery_date TEXT, agreed_due_date TEXT
);
CREATE TABLE IF NOT EXISTS challan_line (
  id INTEGER PRIMARY KEY, challan_id INTEGER, item TEXT, item_label TEXT,
  ordered_qty INTEGER, challan_qty INTEGER, unit TEXT, unit_price REAL
);
CREATE TABLE IF NOT EXISTS receipt (
  id INTEGER PRIMARY KEY AUTOINCREMENT, challan_id INTEGER,
  status TEXT, started_at TEXT, finalized_at TEXT
);
CREATE TABLE IF NOT EXISTS receipt_line (
  id INTEGER PRIMARY KEY AUTOINCREMENT, receipt_id INTEGER, challan_line_id INTEGER,
  item TEXT, ordered_qty INTEGER, challan_qty INTEGER,
  counted_qty INTEGER, damaged_qty INTEGER, accepted_qty INTEGER,
  unit TEXT, asked INTEGER, raw_transcript TEXT, ms_to_save INTEGER
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(force_seed: bool = False) -> None:
    conn = connect()
    conn.executescript(SCHEMA)
    conn.commit()
    count = conn.execute("SELECT COUNT(*) AS n FROM challan").fetchone()["n"]
    if count == 0 or force_seed:
        _seed(conn)
    conn.close()


def _seed(conn: sqlite3.Connection) -> None:
    data = json.loads(SEED_PATH.read_text())
    suppliers = {s["id"]: s for s in data["suppliers"]}
    po_supplier = {po["id"]: po["supplier_id"] for po in data["purchase_orders"]}
    po_agreed = {po["id"]: po.get("agreed_due_date") for po in data["purchase_orders"]}

    for s in data["suppliers"]:
        conn.execute(
            "INSERT OR REPLACE INTO supplier VALUES (?,?,?,?,?,?)",
            (s["id"], s["name"], s["category"], s["activity"],
             s.get("udyam_no"), s.get("reg_date")))

    for ch in data["challans"]:
        sup_id = po_supplier.get(ch["po_id"])
        conn.execute(
            "INSERT OR REPLACE INTO challan VALUES (?,?,?,?,?,?)",
            (ch["id"], ch["po_id"], sup_id, ch["challan_no"],
             ch["delivery_date"], po_agreed.get(ch["po_id"])))
        for ln in ch["lines"]:
            conn.execute(
                "INSERT OR REPLACE INTO challan_line VALUES (?,?,?,?,?,?,?,?)",
                (ln["id"], ch["id"], ln["item"], ln["item_label"],
                 ln["ordered_qty"], ln["challan_qty"], ln["unit"], ln["unit_price"]))
    conn.commit()


# --- repository helpers ----------------------------------------------------

def list_challans() -> list[dict]:
    conn = connect()
    rows = conn.execute(
        """SELECT c.id, c.challan_no, c.delivery_date, c.supplier_id,
                  s.name AS supplier_name
           FROM challan c JOIN supplier s ON s.id = c.supplier_id
           ORDER BY c.delivery_date DESC""").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_challan(challan_id: int) -> Optional[dict]:
    conn = connect()
    ch = conn.execute("SELECT * FROM challan WHERE id=?", (challan_id,)).fetchone()
    if ch is None:
        conn.close()
        return None
    sup = conn.execute("SELECT * FROM supplier WHERE id=?", (ch["supplier_id"],)).fetchone()
    lines = conn.execute(
        "SELECT * FROM challan_line WHERE challan_id=? ORDER BY id", (challan_id,)).fetchall()
    conn.close()
    return {"challan": dict(ch), "supplier": dict(sup) if sup else None,
            "lines": [dict(l) for l in lines]}


def create_receipt(challan_id: int, started_at: str) -> int:
    conn = connect()
    cur = conn.execute(
        "INSERT INTO receipt (challan_id, status, started_at) VALUES (?,?,?)",
        (challan_id, "open", started_at))
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return rid


def get_receipt(receipt_id: int) -> Optional[dict]:
    conn = connect()
    r = conn.execute("SELECT * FROM receipt WHERE id=?", (receipt_id,)).fetchone()
    conn.close()
    return dict(r) if r else None


def saved_line_ids(receipt_id: int) -> set[int]:
    conn = connect()
    rows = conn.execute(
        "SELECT challan_line_id FROM receipt_line WHERE receipt_id=?", (receipt_id,)).fetchall()
    conn.close()
    return {r["challan_line_id"] for r in rows}


def save_receipt_line(receipt_id: int, rl, ms_to_save: Optional[int] = None) -> None:
    conn = connect()
    conn.execute(
        """INSERT INTO receipt_line
           (receipt_id, challan_line_id, item, ordered_qty, challan_qty,
            counted_qty, damaged_qty, accepted_qty, unit, asked, raw_transcript, ms_to_save)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (receipt_id, rl.line_id, rl.item, rl.ordered_qty, rl.challan_qty,
         rl.counted_qty, rl.damaged_qty, rl.accepted_qty, rl.unit,
         1 if rl.asked else 0, rl.raw_transcript, ms_to_save))
    conn.commit()
    conn.close()


def get_receipt_lines(receipt_id: int) -> list[dict]:
    conn = connect()
    rows = conn.execute(
        "SELECT * FROM receipt_line WHERE receipt_id=? ORDER BY id", (receipt_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def finalize_receipt(receipt_id: int, finalized_at: str) -> None:
    conn = connect()
    conn.execute("UPDATE receipt SET status='final', finalized_at=? WHERE id=?",
                 (finalized_at, receipt_id))
    conn.commit()
    conn.close()
