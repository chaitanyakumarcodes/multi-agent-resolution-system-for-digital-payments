from __future__ import annotations

from typing import Any, Dict, Optional

from resolve.data import mock_db


def transaction_retrieval_agent(state: dict) -> Dict[str, Any]:
    dispute = state.get("dispute") or {}
    amount = dispute.get("amount")
    date_iso = dispute.get("date")

    paths = mock_db.default_paths()
    conn = mock_db.connect(paths.sqlite_path)
    try:
        mock_db.init_db(conn)
        mock_db.seed_if_empty(conn)
        txn = mock_db.get_transaction_by_amount_date(conn, amount, date_iso)
        if not txn and amount is not None:
            # fallback: latest by amount
            txn = mock_db.get_transaction_by_amount_date(conn, amount, None)
    finally:
        conn.close()

    return {"transaction": txn or {}}

