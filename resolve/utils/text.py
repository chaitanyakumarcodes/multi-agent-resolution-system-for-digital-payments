from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional


_INR_RE = re.compile(r"(?:₹|INR\s*)\s*([0-9][0-9,]*)(?:\.\d+)?", re.IGNORECASE)
_UPI_RE = re.compile(r"\b[a-z0-9.\-_]{2,}@[a-z]{2,}\b", re.IGNORECASE)


def extract_amount_inr(text: str) -> Optional[int]:
    m = _INR_RE.search(text)
    if not m:
        return None
    raw = m.group(1).replace(",", "")
    try:
        return int(raw)
    except ValueError:
        return None


def extract_upi_id(text: str) -> Optional[str]:
    m = _UPI_RE.search(text)
    return m.group(0) if m else None


def infer_date(text: str, today: Optional[date] = None) -> Optional[str]:
    """
    Best-effort date inference for phrases like:
    - today / yesterday
    - YYYY-MM-DD
    """
    today = today or date.today()

    m = re.search(r"\b(20\d{2})-(\d{2})-(\d{2})\b", text)
    if m:
        try:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            return d.isoformat()
        except ValueError:
            pass

    if re.search(r"\btoday\b", text, re.IGNORECASE):
        return today.isoformat()
    if re.search(r"\byesterday\b", text, re.IGNORECASE):
        return (today - timedelta(days=1)).isoformat()
    return None


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def iso_now() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

