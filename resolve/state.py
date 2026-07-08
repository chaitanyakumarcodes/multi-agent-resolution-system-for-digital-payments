from __future__ import annotations

from typing import Any, Literal, NotRequired, TypedDict


DisputeType = Literal[
    "Merchant_Not_Received",
    "Duplicate_Debit",
    "Unauthorized",
    "Refund_Not_Received",
    "Incorrect_Beneficiary",
    "Failed_Delayed_Reversal",
    "Unknown",
]


class DisputeState(TypedDict, total=False):
    # Inputs
    complaint: str

    # Complaint understanding output
    dispute: dict[str, Any]  # {type, amount, date, upi_id, urgency, ...}

    # Transaction retrieval output
    transaction: dict[str, Any]

    # Evidence packet output
    evidence: dict[str, Any]

    # Policy retrieval output
    policies: list[dict[str, Any]]  # [{id, title, excerpt, source, score}]

    # Timeline reconstruction output
    timeline: list[dict[str, Any]]  # [{ts, event, source}]

    # Decision output
    decision: dict[str, Any]  # {recommendation, reason, confidence, next_step}
    confidence: float

    # Explanation output
    explanation: str

    # Human-in-the-loop
    requires_human_review: bool
    human_review: NotRequired[dict[str, Any]]

