# RBI — Digital Payments & Customer Protection (Sources + Normalized Rules)

This file is a **normalized policy layer** for the Resolve RAG agent.

At the moment, this repo does not yet include verbatim RBI circular text or official RBI PDF links, because **web retrieval is blocked in this environment**.

## What to add here (authoritative RBI sources)

Please add the official RBI circular URLs/PDFs for (at minimum):

- **Customer Protection / Limiting Liability** in unauthorized electronic transactions
- **Harmonisation of Turn Around Time (TAT) and customer compensation** for failed transactions in payment systems
- **Integrated Ombudsman Scheme** (for escalation when entity resolution fails)

Once those links are available (or PDFs are added under `policies/raw/`), we can:
- chunk them into citeable excerpts
- populate the RAG store with accurate clauses + definitions + TATs

## Normalized RBI rules (placeholders; replace with exact circular citations)

### Unauthorized electronic transactions

- **Principle**: customer liability depends on reporting time + whether negligence is established; banks must investigate and apply the prescribed liability framework.
- **Evidence needed**: device binding/auth logs, IP/device fingerprints, SIM swap indicators, beneficiary history, customer reporting timestamp.

### Failed transactions / delayed reversals

- **Principle**: failed transactions should be reversed/returned within the regulator-prescribed TAT; when TAT is breached, customer compensation and escalation obligations apply.
- **Evidence needed**: debit/credit ledger entries, reversal initiation timestamp, switch/PSP error codes, settlement status.

### Escalation & complaint handling

- **Principle**: regulated entities must provide complaint acknowledgement, tracking, and time-bound resolution; unresolved cases can be escalated to the RBI ombudsman mechanism.

