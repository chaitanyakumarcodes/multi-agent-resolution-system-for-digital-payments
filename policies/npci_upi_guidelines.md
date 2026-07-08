# NPCI — UPI Circulars & Dispute/Chargeback Rules (Sources + Normalized Rules)

This file is a **normalized policy layer** for the Resolve RAG agent.

It contains:
- **authoritative NPCI source links** (UPI circulars / operating circulars)
- **machine-usable rule summaries** derived from those sources (no full-text republication)

## Authoritative sources (ingest targets)

- NPCI UPI “Circulars & Notifications” index: `https://www.npci.org.in/what-we-do/upi/circular`
- Example operating circular (chargeback rules/procedures addendum):
  `https://www.npci.org.in/uploads/UPI_OC_No_184_B_FY_2025_26_Addendum_to_OC_184_Modification_in_UPI_chargeback_rules_and_procedures_34dea7d620.pdf`

## Normalized dispute rules (for RAG / reasoning)

### Debit successful, credit not received (receiver bank timeout / not credited)

- **Condition**: Payer account shows debit; receiver/beneficiary credit is `NOT_CREDITED` or `TIMEOUT`.
- **Expected system behavior**: auto-reversal / return should be triggered as per NPCI-defined TAT for the relevant UPI scenario/code.
- **Recommendation**: refund/return to payer if credit/settlement does not complete; escalate when TAT breached with UTR, PSP reference, and bank logs.

### Merchant denies receipt (P2M) but payer shows “success”

- **Condition**: PSP/app shows success; merchant claims not received; receiver bank credit unclear.
- **Investigation**: verify receiver-bank credit status, settlement status, and switch/PSP logs; avoid closing based on PSP “success” alone.
- **Recommendation**: if receiver credit not completed, treat as credit-not-received and initiate reversal/chargeback per NPCI dispute procedures.

### Duplicate debit / duplicate success for same intent

- **Condition**: multiple successful debits of the same amount for same payee within a short window and evidence indicates duplicate initiation/retry.
- **Recommendation**: reverse/refund the extra debit; ensure beneficiary is not credited twice for the same intent; capture retry history and request IDs.

### Failed / timed-out transactions with debit posted

- **Condition**: transaction failed/timed out at receiver/switch but debit is posted at payer bank.
- **Expected behavior**: system-led reversal/return within NPCI-defined TAT; compensation/penalty may apply under applicable rule set when TAT breached.
- **Recommendation**: expedite reversal; if breached, raise formal dispute with full evidence packet and reference to NPCI circular governing that scenario.

