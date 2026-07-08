from __future__ import annotations

from typing import Any


def fetch_sender_bank_response(transaction: dict[str, Any]) -> dict[str, Any]:
    # Simulated structured response payload
    return {
        "bank": transaction["sender_bank"],
        "debit_status": "DEBITED" if transaction["status"] in ("SUCCESS", "PENDING") else "NOT_DEBITED",
        "utr": transaction["utr"],
        "account_ref": "ACCT_REF_" + transaction["txn_id"],
    }


def fetch_receiver_bank_response(transaction: dict[str, Any]) -> dict[str, Any]:
    return {
        "bank": transaction["receiver_bank"],
        "credit_status": transaction["receiver_credit_status"],
        "beneficiary_vpa": transaction["receiver_vpa"],
    }


def fetch_psp_response(transaction: dict[str, Any]) -> dict[str, Any]:
    # PSP view is usually closer to switch + bank outcomes
    return {
        "psp_txn_id": "PSP_" + transaction["txn_id"],
        "switch_status": "PROCESSED" if transaction["status"] != "FAILED" else "REJECTED",
        "settlement_status": transaction["settlement_status"],
    }


def fetch_merchant_response(transaction: dict[str, Any]) -> dict[str, Any]:
    # For demos: merchant denies receipt if receiver not credited/timeout
    received = transaction["receiver_credit_status"] == "CREDITED"
    return {
        "merchant_vpa": transaction["receiver_vpa"],
        "merchant_claim": "RECEIVED" if received else "NOT_RECEIVED",
    }

