import sys
sys.path.insert(0, 'backend/app')
from core.supabase_client import supabase

print("=" * 50)
print("SUPABASE CONNECTION & DATA CHECK")
print("=" * 50)

# 1. Check transactions table
print("\n[1] TRANSACTIONS TABLE")
try:
    res = supabase.table("transactions").select("id,amount,merchant,decision,created_at").order("created_at", desc=True).limit(10).execute()
    txns = res.data or []
    print(f"    Status : CONNECTED OK")
    print(f"    Total rows fetched : {len(txns)}")
    if txns:
        print(f"    Most recent transactions:")
        for t in txns:
            print(f"      ID={t.get('id','?')}  merchant={t.get('merchant','?')}  amount={t.get('amount',0)}  decision={t.get('decision','?')}")
    else:
        print("    (No transactions saved yet)")
except Exception as e:
    print(f"    ERROR: {e}")

# 2. Check users table
print("\n[2] USERS TABLE")
try:
    res = supabase.table("users").select("id,email,role").limit(10).execute()
    users = res.data or []
    print(f"    Status : CONNECTED OK")
    print(f"    Total rows : {len(users)}")
    for u in users:
        print(f"      email={u.get('email','?')}  role={u.get('role','?')}")
except Exception as e:
    print(f"    ERROR: {e}")

# 3. Try saving a test transaction and reading it back
print("\n[3] WRITE + READ TEST")
try:
    import uuid, datetime
    test_id = "TXN-TEST-PROBE"
    payload = {
        "id": test_id,
        "amount": 1.0,
        "merchant": "__test_probe__",
        "merchant_type": "grocery",
        "cardholder": "Test User",
        "timestamp": datetime.datetime.now().isoformat(),
        "time_of_day": 12,
        "account_age_days": 365,
        "device_age_days": 180,
        "credit_score": 700,
        "num_transactions_1h": 1,
        "distance_from_home_km": 0.0,
        "is_new_beneficiary": False,
        "country_risk_score": 0.1,
        "risk_score": 0.05,
        "decision": "pending",
        "pattern": "Test",
        "feature_importances": {},
        "comparable_fraud_rate": 0.05,
        "similar_cases": 1,
        "created_by": None,
        "decided_by": None,
        "decided_at": None,
    }
    supabase.table("transactions").upsert(payload).execute()
    # Read it back
    readback = supabase.table("transactions").select("id,merchant").eq("id", test_id).execute()
    if readback.data:
        print(f"    Write+Read : OK  (saved and retrieved test row)")
    else:
        print(f"    Write+Read : FAILED (row not found after write)")
    # Cleanup
    supabase.table("transactions").delete().eq("id", test_id).execute()
    print(f"    Cleanup    : OK  (test row deleted)")
except Exception as e:
    print(f"    ERROR: {e}")

print("\n" + "=" * 50)
print("SUMMARY: All operations above go to Supabase (PostgreSQL).")
print("There is NO local fallback storage - data must reach Supabase.")
print("=" * 50)
