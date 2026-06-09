from typing import Optional

TRANSACTIONS = [
    # Transactions start empty.

]

_txn_index = {t["id"]: t for t in TRANSACTIONS}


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
    return _txn_index.get(txn_id)
