from __future__ import annotations

import argparse
import json
import sys

from resolve.graph import graph


def main() -> None:
    ap = argparse.ArgumentParser(description="Resolve: multi-agent UPI dispute resolution demo")
    ap.add_argument("--complaint", required=True, help="Natural language dispute complaint")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = ap.parse_args()

    # Windows consoles often default to cp1252; force UTF-8 for ₹ etc.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    out = graph.invoke({"complaint": args.complaint})
    if args.pretty:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()

