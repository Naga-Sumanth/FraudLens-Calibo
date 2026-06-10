from typing import Optional
import sys
import os
import uuid

# Add parent directory to path to allow imports from core
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from core.supabase_client import supabase

def get_all_transactions() -> list[dict]:
    try:
        response = supabase.table("transactions").select("*").execute()
        return response.data or []
    except Exception as e:
        print(f"Error loading transactions from Supabase: {e}")
        return []

USER_ACCOUNTS = {
    "user1": {
        "name": "Jamie Clarke",
        "balance": 4250.00,
        "account_number": "****4821",
        "account_age_days": 730,
        "device_age_days": 420,
        "credit_score": 742,
    },
    "user2": {
        "name": "Sam Patel",
        "balance": 12800.00,
        "account_number": "****9037",
        "account_age_days": 1240,
        "device_age_days": 680,
        "credit_score": 785,
    },
}

def get_transaction(txn_id: str) -> Optional[dict]:
    try:
        res = supabase.table("transactions").select("*").eq("id", txn_id).execute()
        return res.data[0] if res.data else None
    except Exception:
        return None

def is_valid_uuid(val):
    try:
        uuid.UUID(str(val))
        return True
    except ValueError:
        return False

def save_transaction(txn: dict):
    try:
        # Check and fix UUID fields for usernames
        for field in ["created_by", "submitted_by_user", "family_approver", "decided_by", "family_approved_by"]:
            if field in txn and txn[field] and not is_valid_uuid(txn[field]):
                txn[field] = None
                
        supabase.table("transactions").upsert(txn).execute()
    except Exception as e:
        with open("scratch.txt", "w") as f:
            f.write(str(e))
        print(f"Error saving transaction: {e}")

def delete_transaction_record(txn_id: str):
    try:
        supabase.table("transactions").delete().eq("id", txn_id).execute()
    except Exception as e:
        print(f"Error deleting transaction: {e}")
