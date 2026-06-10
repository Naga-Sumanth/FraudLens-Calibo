"""
seed_users.py
=============
Seeds all 4 FraudLens users into Supabase Auth + the `users` table.

Run once:
    .\.venv\Scripts\python.exe seed_users.py

What it does:
  1. Creates each user in Supabase Auth (email = username@fraudlens.internal)
  2. Inserts a matching row into the public `users` table with role + full_name
  3. Prints a mapping of username -> UUID so you can see the result

Safe to re-run: uses upsert, won't duplicate rows.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend", "app"))

from core.supabase_client import supabase

# ── User definitions (mirrors USERS dict in main.py) ─────────────────────────
USERS = [
    {"username": "analyst", "password": "fraud2024",  "role": "analyst", "full_name": "Alex Chen"},
    {"username": "senior",  "password": "senior2024", "role": "senior",  "full_name": "Dr. Priya Mehta"},
    {"username": "user1",   "password": "user2024",   "role": "user",    "full_name": "Jamie Clarke"},
    {"username": "user2",   "password": "user2024",   "role": "user",    "full_name": "Sam Patel"},
]

print("=" * 60)
print("FraudLens — Supabase User Seeder")
print("=" * 60)

username_to_uuid = {}

for u in USERS:
    email = f"{u['username']}@fraudlens.internal"
    print(f"\n[{u['username']}]  email={email}  role={u['role']}")

    # Step 1: Create in Supabase Auth (admin API — bypasses email confirmation)
    auth_uid = None
    try:
        result = supabase.auth.admin.create_user({
            "email": email,
            "password": u["password"],
            "email_confirm": True,
            "user_metadata": {
                "full_name": u["full_name"],
                "role": u["role"],
                "username": u["username"],
            },
        })
        auth_uid = result.user.id
        print(f"  Auth  : Created  (uid={auth_uid})")
    except Exception as e:
        err_msg = str(e)
        # If user already exists, fetch their existing UUID
        if "already been registered" in err_msg or "already exists" in err_msg or "422" in err_msg:
            try:
                # List users and find by email
                all_auth = supabase.auth.admin.list_users()
                for au in all_auth:
                    if au.email == email:
                        auth_uid = au.id
                        break
                if auth_uid:
                    print(f"  Auth  : Already exists (uid={auth_uid})")
                else:
                    print(f"  Auth  : Already exists but could not retrieve UID — skipping")
                    continue
            except Exception as e2:
                print(f"  Auth  : ERROR listing users: {e2}")
                continue
        else:
            print(f"  Auth  : ERROR: {e}")
            continue

    if not auth_uid:
        print(f"  Auth  : Could not get UID — skipping users table insert")
        continue

    username_to_uuid[u["username"]] = auth_uid

    # Step 2: Upsert into public `users` table
    try:
        row = {
            "id":        auth_uid,
            "full_name": u["full_name"],
            "role":      u["role"],
            "username":  u["username"],
        }
        supabase.table("users").upsert(row).execute()
        print(f"  DB    : Upserted into users table")
    except Exception as e:
        err_msg = str(e)
        # Some schemas may not have a `username` column — try without it
        if "username" in err_msg:
            try:
                row_no_uname = {
                    "id":        auth_uid,
                    "full_name": u["full_name"],
                    "role":      u["role"],
                }
                supabase.table("users").upsert(row_no_uname).execute()
                print(f"  DB    : Upserted (without username column)")
            except Exception as e2:
                print(f"  DB    : ERROR: {e2}")
        else:
            print(f"  DB    : ERROR: {e}")

print("\n" + "=" * 60)
print("Username → Supabase UUID mapping:")
print("=" * 60)
for uname, uid in username_to_uuid.items():
    print(f"  {uname:10s} → {uid}")

# Step 3: Save mapping to a .env-style file for reference
mapping_path = os.path.join(os.path.dirname(__file__), "user_uuid_map.txt")
with open(mapping_path, "w") as f:
    f.write("# FraudLens username -> Supabase UUID mapping\n")
    for uname, uid in username_to_uuid.items():
        f.write(f"{uname}={uid}\n")
print(f"\nMapping saved to: {mapping_path}")

# Step 4: Verify users table
print("\n[Verification] users table contents:")
try:
    res = supabase.table("users").select("*").execute()
    rows = res.data or []
    if rows:
        for row in rows:
            print(f"  {row}")
    else:
        print("  (still empty — check table schema / RLS policies)")
except Exception as e:
    print(f"  ERROR: {e}")

print("\nDone! Users are now in Supabase Auth + users table.")
print("The app will now correctly track created_by and decided_by as real UUIDs.")
