from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional


@dataclass(frozen=True)
class DbPaths:
    root: Path

    @property
    def sqlite_path(self) -> Path:
        return self.root / "resolve_mock.sqlite"


def default_paths() -> DbPaths:
    root = Path(os.environ.get("RESOLVE_DATA_DIR", Path(__file__).resolve().parents[2] / ".data"))
    root.mkdir(parents=True, exist_ok=True)
    return DbPaths(root=root)


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
          txn_id TEXT PRIMARY KEY,
          utr TEXT NOT NULL,
          amount_inr INTEGER NOT NULL,
          created_at TEXT NOT NULL,
          sender_vpa TEXT NOT NULL,
          receiver_vpa TEXT NOT NULL,
          sender_bank TEXT NOT NULL,
          receiver_bank TEXT NOT NULL,
          status TEXT NOT NULL,                 -- SUCCESS|FAILED|PENDING
          receiver_credit_status TEXT NOT NULL, -- CREDITED|NOT_CREDITED|TIMEOUT
          settlement_status TEXT NOT NULL       -- SETTLED|PENDING|NOT_SETTLED
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          txn_id TEXT NOT NULL,
          ts TEXT NOT NULL,
          source TEXT NOT NULL,   -- CUSTOMER|SENDER_BANK|NPCI|RECEIVER_BANK|MERCHANT|SYSTEM
          event TEXT NOT NULL,
          details_json TEXT,
          FOREIGN KEY (txn_id) REFERENCES transactions(txn_id)
        )
        """
    )
    conn.commit()


def seed_if_empty(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(1) AS n FROM transactions")
    n = int(cur.fetchone()["n"])
    if n > 0:
        return

    now = datetime.utcnow().replace(microsecond=0)

    # Scenario A: debit success, receiver timeout, reversal pending
    txn_a = {
        "txn_id": "TXN_10001",
        "utr": "UTR1234567890",
        "amount_inr": 850,
        "created_at": (now - timedelta(days=1, hours=2)).isoformat() + "Z",
        "sender_vpa": "chaitanya@okhdfcbank",
        "receiver_vpa": "merchant@okicici",
        "sender_bank": "HDFC",
        "receiver_bank": "ICICI",
        "status": "SUCCESS",
        "receiver_credit_status": "TIMEOUT",
        "settlement_status": "PENDING",
    }

    # Scenario B: duplicate debit
    txn_b1 = {
        "txn_id": "TXN_20001",
        "utr": "UTR2000100011",
        "amount_inr": 1200,
        "created_at": (now - timedelta(hours=3)).isoformat() + "Z",
        "sender_vpa": "alice@okaxis",
        "receiver_vpa": "bob@oksbi",
        "sender_bank": "AXIS",
        "receiver_bank": "SBI",
        "status": "SUCCESS",
        "receiver_credit_status": "CREDITED",
        "settlement_status": "SETTLED",
    }
    txn_b2 = dict(txn_b1)
    txn_b2["txn_id"] = "TXN_20002"
    txn_b2["utr"] = "UTR2000100012"
    txn_b2["created_at"] = (now - timedelta(hours=2, minutes=58)).isoformat() + "Z"

    for txn in (txn_a, txn_b1, txn_b2):
        cur.execute(
            """
            INSERT INTO transactions (
              txn_id, utr, amount_inr, created_at, sender_vpa, receiver_vpa,
              sender_bank, receiver_bank, status, receiver_credit_status, settlement_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                txn["txn_id"],
                txn["utr"],
                txn["amount_inr"],
                txn["created_at"],
                txn["sender_vpa"],
                txn["receiver_vpa"],
                txn["sender_bank"],
                txn["receiver_bank"],
                txn["status"],
                txn["receiver_credit_status"],
                txn["settlement_status"],
            ),
        )

    def add_event(txn_id: str, ts: datetime, source: str, event: str) -> None:
        cur.execute(
            "INSERT INTO events (txn_id, ts, source, event, details_json) VALUES (?, ?, ?, ?, ?)",
            (txn_id, ts.isoformat() + "Z", source, event, None),
        )

    base = now - timedelta(days=1, hours=2)
    add_event("TXN_10001", base + timedelta(seconds=0), "CUSTOMER", "Customer initiated payment")
    add_event("TXN_10001", base + timedelta(seconds=3), "SENDER_BANK", "Debit approved by sender bank")
    add_event("TXN_10001", base + timedelta(seconds=6), "NPCI", "Switch processed request")
    add_event("TXN_10001", base + timedelta(seconds=8), "RECEIVER_BANK", "Receiver bank timeout")
    add_event("TXN_10001", base + timedelta(minutes=83), "SYSTEM", "Auto reversal scheduled")

    base2 = now - timedelta(hours=3)
    add_event("TXN_20001", base2 + timedelta(seconds=0), "CUSTOMER", "Customer initiated payment")
    add_event("TXN_20001", base2 + timedelta(seconds=2), "SENDER_BANK", "Debit approved by sender bank")
    add_event("TXN_20001", base2 + timedelta(seconds=5), "NPCI", "Switch processed request")
    add_event("TXN_20001", base2 + timedelta(seconds=8), "RECEIVER_BANK", "Receiver bank credited beneficiary")

    base3 = now - timedelta(hours=2, minutes=58)
    add_event("TXN_20002", base3 + timedelta(seconds=0), "CUSTOMER", "Customer initiated payment")
    add_event("TXN_20002", base3 + timedelta(seconds=2), "SENDER_BANK", "Debit approved by sender bank")
    add_event("TXN_20002", base3 + timedelta(seconds=5), "NPCI", "Switch processed request")
    add_event("TXN_20002", base3 + timedelta(seconds=8), "RECEIVER_BANK", "Receiver bank credited beneficiary")

    conn.commit()


def get_transaction_by_amount_date(
    conn: sqlite3.Connection, amount_inr: Optional[int], date_iso: Optional[str]
) -> Optional[dict[str, Any]]:
    cur = conn.cursor()
    if amount_inr is None:
        return None

    if date_iso:
        cur.execute(
            """
            SELECT * FROM transactions
            WHERE amount_inr = ?
              AND substr(created_at, 1, 10) = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (amount_inr, date_iso),
        )
    else:
        cur.execute(
            """
            SELECT * FROM transactions
            WHERE amount_inr = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (amount_inr,),
        )
    row = cur.fetchone()
    return dict(row) if row else None


def get_events(conn: sqlite3.Connection, txn_id: str) -> list[dict[str, Any]]:
    cur = conn.cursor()
    cur.execute("SELECT * FROM events WHERE txn_id = ? ORDER BY ts ASC", (txn_id,))
    return [dict(r) for r in cur.fetchall()]


def find_possible_duplicates(conn: sqlite3.Connection, amount_inr: int, sender_vpa: str) -> list[dict[str, Any]]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT * FROM transactions
        WHERE amount_inr = ?
          AND sender_vpa = ?
        ORDER BY created_at DESC
        LIMIT 5
        """,
        (amount_inr, sender_vpa),
    )
    return [dict(r) for r in cur.fetchall()]

