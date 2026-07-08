from __future__ import annotations

import re
from typing import Any, Dict

from resolve.utils.text import extract_amount_inr, extract_upi_id, infer_date, normalize_ws


def classify_dispute(complaint: str) -> str:
    c = complaint.lower()
    if "duplicate" in c or "twice" in c or "double" in c:
        return "Duplicate_Debit"
    if "unauthor" in c or "fraud" in c or "didn't do" in c:
        return "Unauthorized"
    if "refund" in c and ("not" in c or "pending" in c or "didn't" in c):
        return "Refund_Not_Received"
    if "wrong" in c and ("beneficiary" in c or "upi" in c or "sent to" in c):
        return "Incorrect_Beneficiary"
    if ("debited" in c or "deducted" in c) and ("not received" in c or "didn't receive" in c or "denies" in c):
        return "Merchant_Not_Received"
    if ("failed" in c or "timeout" in c) and ("reversal" in c or "reversed" in c or "return" in c):
        return "Failed_Delayed_Reversal"
    return "Unknown"


def urgency(complaint: str) -> str:
    if re.search(r"\b(urgent|immediately|asap|right now)\b", complaint, re.IGNORECASE):
        return "high"
    return "normal"


def complaint_understanding_agent(state: dict) -> Dict[str, Any]:
    complaint = normalize_ws(state.get("complaint", ""))
    d_type = classify_dispute(complaint)
    return {
        "dispute": {
            "type": d_type,
            "amount": extract_amount_inr(complaint),
            "date": infer_date(complaint),
            "upi_id": extract_upi_id(complaint),
            "urgency": urgency(complaint),
            "raw": complaint,
        }
    }

