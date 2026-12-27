"""Append-only decision log. Rows are added, never edited."""
import sqlite3
from datetime import datetime, timezone


def _connect(path):
    con = sqlite3.connect(path)
    con.execute("""CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY, at_utc TEXT, session TEXT, dataset TEXT, result_id TEXT,
        invoice_no TEXT, category TEXT, decision TEXT, message TEXT)""")
    return con


def log_decision(path, session, dataset, result, decision, message):
    if decision not in ("approved", "rejected"):
        raise ValueError("decision must be approved or rejected")
    con = _connect(path)
    with con:
        con.execute(
            "INSERT INTO decisions (at_utc, session, dataset, result_id, invoice_no, category, decision, message)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(timespec="seconds"), session, dataset,
             result["id"], result["invoice_no"], result["category"], decision, message))
    con.close()


def history(path, session, dataset):
    con = _connect(path)
    cur = con.execute(
        "SELECT at_utc, invoice_no, category, decision, message, result_id FROM decisions"
        " WHERE session = ? AND dataset = ? ORDER BY id", (session, dataset))
    names = [d[0] for d in cur.description]
    rows = [dict(zip(names, r)) for r in cur.fetchall()]
    con.close()
    return rows
