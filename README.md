# Resolve — Multi-Agent AI Dispute Resolution (UPI)

An end-to-end multi-agent dispute investigation + recommendation pipeline orchestrated with **LangGraph**.

## What you get

- Multi-agent workflow with a shared `DisputeState`
- Mock transaction retrieval (SQLite) + mock banking/PSP “API”
- Evidence packet aggregation
- Policy retrieval (local TF‑IDF “vector DB”) over NPCI/RBI-style guideline snippets
- Timeline reconstruction
- Resolution recommendation + confidence + explainable rationale
- Human-in-the-loop gate (graph interrupt-style node)
- CLI runner + optional Flask server

## Quickstart

Create a venv and install deps:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run a sample complaint via CLI:

```bash
python -m resolve.cli --complaint "I paid ₹850 to a merchant yesterday through UPI. Money was deducted but the merchant says he didn't receive it."
```

Run the API server:

```bash
python -m flask --app resolve.api run --reload
```

Open the UI:

- `http://127.0.0.1:5000/`

Then POST:

```bash
curl -X POST http://127.0.0.1:8000/resolve -H "Content-Type: application/json" -d "{\"complaint\":\"Duplicate debit of ₹1200 today\"}"
```

## Notes

- This project is **offline-first**: no external LLM key is required. “LLM” steps are implemented with deterministic heuristics so you can run end-to-end.
- You can later swap the heuristic logic for a real LLM call (OpenAI/Azure/Bedrock/etc.) at the agent boundaries.

