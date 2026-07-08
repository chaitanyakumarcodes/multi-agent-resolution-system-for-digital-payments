from __future__ import annotations

from typing import Any, Dict


def explanation_generation_agent(state: dict) -> Dict[str, Any]:
    dispute = state.get("dispute") or {}
    txn = state.get("transaction") or {}
    decision = state.get("decision") or {}
    policies = state.get("policies") or []

    policy_lines = []
    for p in policies[:2]:
        policy_lines.append(f"- {p.get('source')} — {p.get('title')} (score={p.get('score'):.2f})")

    expl = (
        f"Dispute type: {dispute.get('type')}\n"
        f"Matched transaction: {txn.get('txn_id') or 'N/A'} (UTR: {txn.get('utr') or 'N/A'})\n\n"
        f"Recommendation: {decision.get('recommendation')}\n"
        f"Reason: {decision.get('reason')}\n"
        f"Next step: {decision.get('next_step')}\n\n"
        "Supporting policy signals:\n"
        + ("\n".join(policy_lines) if policy_lines else "- (no policy matches)\n")
    )

    return {"explanation": expl}

