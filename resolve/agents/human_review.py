from __future__ import annotations

from typing import Any, Dict


def human_review_gate_agent(state: dict) -> Dict[str, Any]:
    """
    Simple human-in-the-loop gate:
    - if confidence < 0.90, require review
    - else auto-approve
    """
    conf = float(state.get("confidence") or 0.0)
    requires = conf < 0.90
    return {"requires_human_review": requires}

