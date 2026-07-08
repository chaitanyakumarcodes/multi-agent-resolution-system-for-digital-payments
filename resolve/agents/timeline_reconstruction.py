from __future__ import annotations

from typing import Any, Dict, List


def timeline_reconstruction_agent(state: dict) -> Dict[str, Any]:
    ev = (state.get("evidence") or {}).get("packet") or {}
    events = ev.get("events") or []

    timeline: List[dict[str, Any]] = []
    for e in events:
        timeline.append({"ts": e.get("ts"), "event": e.get("event"), "source": e.get("source")})

    return {"timeline": timeline}

