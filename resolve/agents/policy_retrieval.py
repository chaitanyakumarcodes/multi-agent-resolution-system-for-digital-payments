from __future__ import annotations

from typing import Any, Dict

from resolve.policy.policy_store import default_policy_store


def policy_retrieval_agent(state: dict) -> Dict[str, Any]:
    dispute = state.get("dispute") or {}
    txn = state.get("transaction") or {}

    # Build a query that mixes complaint + txn signals.
    q = " ".join(
        [
            str(dispute.get("type") or ""),
            str(dispute.get("raw") or ""),
            str(txn.get("status") or ""),
            str(txn.get("receiver_credit_status") or ""),
            str(txn.get("settlement_status") or ""),
        ]
    ).strip()

    store = default_policy_store()
    hits = store.query(q, k=4) if q else []
    return {"policies": hits}

