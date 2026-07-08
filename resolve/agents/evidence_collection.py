from __future__ import annotations

from typing import Any, Dict

from resolve.data import mock_db
from resolve.tools import mock_banking_api


def evidence_collection_agent(state: dict) -> Dict[str, Any]:
    txn = state.get("transaction") or {}
    if not txn or not txn.get("txn_id"):
        return {"evidence": {"errors": ["No transaction matched for complaint"], "packet": {}}}

    paths = mock_db.default_paths()
    conn = mock_db.connect(paths.sqlite_path)
    try:
        events = mock_db.get_events(conn, txn["txn_id"])
    finally:
        conn.close()

    packet = {
        "sender_bank_response": mock_banking_api.fetch_sender_bank_response(txn),
        "receiver_bank_response": mock_banking_api.fetch_receiver_bank_response(txn),
        "psp_response": mock_banking_api.fetch_psp_response(txn),
        "merchant_response": mock_banking_api.fetch_merchant_response(txn),
        "settlement_logs": {"settlement_status": txn.get("settlement_status")},
        "events": events,
    }

    return {"evidence": {"packet": packet, "errors": []}}

