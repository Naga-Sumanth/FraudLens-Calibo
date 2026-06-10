import sys
sys.path.insert(0, 'backend/app')
from core.supabase_client import supabase

res = supabase.table("transactions").select("*").execute()
txns = res.data or []
print(f"Total transactions in Supabase: {len(txns)}")
if txns:
    print("Columns:", list(txns[0].keys()))
    print()
    for t in txns:
        tid = t.get("id","?")
        merch = t.get("merchant","?")
        mtype = t.get("merchant_type","?")
        amt = t.get("amount","?")
        dec = t.get("decision","?")
        risk = t.get("risk_score","?")
        pat = t.get("pattern","?")
        card = t.get("cardholder","?")
        created = t.get("created_at","?")
        decided = t.get("decided_by","—")
        print(f"  ID        : {tid}")
        print(f"  Merchant  : {merch} ({mtype})")
        print(f"  Amount    : {amt}")
        print(f"  Decision  : {dec}")
        print(f"  Risk Score: {risk}")
        print(f"  Pattern   : {pat}")
        print(f"  Cardholder: {card}")
        print(f"  Created   : {created}")
        print(f"  Decided by: {decided}")
        print()
else:
    print("(No rows found)")
