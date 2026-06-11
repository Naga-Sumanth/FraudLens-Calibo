import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
import sys

from backend.app.data import data
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeSerializer, BadSignature
from openai import OpenAI
from backend.app.services.model_loader import load_fraudlens_model


sys.path.insert(0, os.path.dirname(__file__))
from data.data import get_all_transactions, get_transaction, USER_ACCOUNTS, save_transaction, delete_transaction_record
from data.knowledge_base import LIVE_DOCUMENTS, save_documents
from services.rag import FraudRAG
from data.copilot import get_copilot_steps

SECRET_KEY  = os.environ.get("SESSION_SECRET", "dev-fallback-key")
GROK_API_KEY = os.environ.get("GROK_API_KEY")

signer   = URLSafeSerializer(SECRET_KEY, salt="session")
sessions: dict[str, dict] = {}

USERS = {
    "analyst": {"password": "fraud2024",  "role": "analyst", "name": "Alex Chen"},
    "senior":  {"password": "senior2024", "role": "senior",  "name": "Dr. Priya Mehta"},
    "user1":   {"password": "user2024",   "role": "user",    "name": "Jamie Clarke"},
    "user2":   {"password": "user2024",   "role": "user",    "name": "Sam Patel"},
}

# ── Family Guardian ───────────────────────────────────────────────────────────
# user1 (Jamie = Father) large transfers need user2 (Sam = Son) approval
FAMILY_LINKS: dict[str, str] = {
    "user1": "user2",
}
FAMILY_APPROVAL_THRESHOLD = 5000.0  # £5,000+

FAMILY_NAMES = {
    "user1": "Jamie Clarke",
    "user2": "Sam Patel",
}
FAMILY_RELATIONS = {
    "user1": "Father",
    "user2": "Son",
}

# ── RBI Cooling Periods ───────────────────────────────────────────────────────
RBI_COOLING_MINUTES: dict[str, int] = {
    "bank_transfer":      30,
    "card_payment":       15,
    "international_wire": 120,
    "cryptocurrency":     240,   # RBI digital asset guidelines
    "mobile_payment":     30,
}

grok_client: Optional[OpenAI] = None
if GROK_API_KEY:
    grok_client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROK_API_KEY)

app = FastAPI()
_PKG_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.dirname(os.path.dirname(_PKG_DIR))
app.mount("/static", StaticFiles(directory=os.path.join(ROOT_DIR, "frontend", "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(ROOT_DIR, "frontend", "templates"))

# ── RAG Engine — initialised once at startup ───────────────────────────────
rag_engine = FraudRAG(LIVE_DOCUMENTS)
rag_engine.fit(LIVE_DOCUMENTS)

fraudlens_model = load_fraudlens_model()

#from backend.app.services.model_loader import (
    #load_fraudlens_shap
#)

#fraudlens_shap = load_fraudlens_shap()

#print("\n===== SHAP INFORMATION =====")

#print(type(fraudlens_shap))

#if isinstance(fraudlens_shap, dict):

 #   print("\nKeys:")

  #  for key in fraudlens_shap.keys():

   #     print("-", key)

#print("============================\n")

from backend.app.services.fraudlens_ml_service import (
    build_fraudlens_features,
    get_ml_probability,
    calculate_hybrid_score
)



# ── Helpers ───────────────────────────────────────────────────────────────────

def get_session(request: Request) -> Optional[dict]:
    token = request.cookies.get("session_id")
    if not token:
        return None
    try:
        session_id = signer.loads(token)
        return sessions.get(session_id)
    except BadSignature:
        return None


def risk_level(score: float) -> str:
    if score >= 0.75: return "high"
    if score >= 0.45: return "medium"
    return "low"


# Cache of username -> Supabase UUID (populated on first use)
_user_uuid_cache: dict[str, str] = {
    "analyst": "0966646c-0802-4a7a-b0dc-cd5d352572c6",
    "senior":  "ab1c6406-b123-4fb2-97f9-2b52dff2085e",
    "user1":   "4abfc23e-e767-46cb-a1ff-89214fabf052",
    "user2":   "ba71d7a9-fd9c-479b-ac0f-770ed8e6f00d",
}

def get_user_uuid(username: str) -> str | None:
    """Return the Supabase UUID for a given username, or None if not found."""
    if username in _user_uuid_cache:
        return _user_uuid_cache[username]
    try:
        from core.supabase_client import supabase as _sb
        res = _sb.table("users").select("id").eq("username", username).execute()
        if res.data:
            uid = res.data[0]["id"]
            _user_uuid_cache[username] = uid
            return uid
    except Exception:
        pass
    return None


def enrich_transfer(t: dict, now: datetime) -> dict:
    """Add cooling_active, cooling_remaining_mins to a transfer dict."""
    result = dict(t)
    cooling_until_str = t.get("cooling_until")
    if cooling_until_str:
        cooling_dt = datetime.strptime(cooling_until_str, "%Y-%m-%d %H:%M:%S")
        remaining  = max(0, int((cooling_dt - now).total_seconds()))
        result["cooling_active"]        = remaining > 0
        result["cooling_remaining_mins"] = remaining // 60
        result["cooling_remaining_secs"] = remaining % 60
    else:
        result["cooling_active"]         = False
        result["cooling_remaining_mins"] = 0
        result["cooling_remaining_secs"] = 0
    return result


def compute_risk(d: dict) -> tuple:
    velocity   = float(d.get("num_transactions_1h", 1))
    device_age = float(d.get("device_age_days", 180))
    new_ben    = bool(d.get("is_new_beneficiary", False))
    distance   = float(d.get("distance_from_home_km", 0))
    hour       = int(d.get("time_of_day", 12))
    country_r  = float(d.get("country_risk_score", 0.2))
    acct_age   = float(d.get("account_age_days", 365))
    credit     = float(d.get("credit_score", 700))
    amount     = float(d.get("amount", 100))

    fi = {
        "num_transactions_1h":   round(min((velocity - 2) / 16.0, 0.32), 3),
        "device_age_days":       round(max(min((8 - device_age) / 28.0, 0.28), -0.12), 3),
        "is_new_beneficiary":    0.15 if new_ben else -0.04,
        "distance_from_home_km": round(min(distance / 7000.0 * 0.22, 0.22), 3),
        "time_of_day":           0.10 if (hour < 5 or hour >= 23) else (0.04 if hour >= 22 else -0.02),
        "country_risk_score":    round((country_r - 0.25) * 0.28, 3),
        "account_age_days":      round(max(min((120 - acct_age) / 400.0, 0.13), -0.14), 3),
        "credit_score":          round(min((720 - credit) / 1400.0, 0.06), 3),
        "amount":                round(min(amount / 35000.0, 0.06), 3),
    }
    base       = 0.12
    risk_score = round(min(max(base + sum(max(v, 0) for v in fi.values()), 0.05), 0.98), 2)

    pos = {k: v for k, v in fi.items() if v > 0}
    top = max(pos, key=pos.get) if pos else "num_transactions_1h"
    pattern_map = {
        "num_transactions_1h":   "Velocity Attack",
        "device_age_days":       "New Device",
        "is_new_beneficiary":    "New Beneficiary",
        "distance_from_home_km": "Geographic Anomaly",
        "time_of_day":           "Off-Hours Activity",
        "country_risk_score":    "High-Risk Country",
        "account_age_days":      "New Account",
        "credit_score":          "Credit Risk",
        "amount":                "Large Amount",
    }
    pattern = pattern_map.get(top, "Anomalous Pattern")

    all_txns = get_all_transactions()
    similar             = [t for t in all_txns if abs(t["risk_score"] - risk_score) < 0.18]
    fraud_in_similar    = [t for t in similar if t.get("decision") == "suspicious"]
    comparable_fraud_rate = round(len(fraud_in_similar) / max(len(similar), 1), 2)
    similar_cases       = max(len(similar) * 12, 40)

    return risk_score, fi, pattern, comparable_fraud_rate, similar_cases


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    session = get_session(request)
    if session:
        dest = "/user" if session["role"] == "user" else "/dashboard"
        return RedirectResponse(dest, status_code=302)
    return templates.TemplateResponse(request, "login.html", {"error": None})


@app.post("/login")
async def login(request: Request,
                username: str = Form(...),
                password: str = Form(...)):
    # Attempt Supabase Auth first
    try:
        from core.supabase_client import supabase
        email = username if "@" in username else f"{username}@example.com"
        res = supabase.auth.sign_in_with_password({"email": email, "password": password})
        if res.user:
            user_data = supabase.table("users").select("*").eq("id", res.user.id).execute()
            if user_data.data:
                role = user_data.data[0].get("role", "user")
                name = user_data.data[0].get("full_name", username)
            else:
                role = "user"
                name = username
            
            app_username = username.split('@')[0] if "@" in username else username
            
            session_id = str(uuid.uuid4())
            sessions[session_id] = {"username": app_username, "role": role, "name": name, "supabase_token": res.session.access_token}
            token = signer.dumps(session_id)
            dest  = "/user" if role == "user" else "/dashboard"
            resp  = RedirectResponse(dest, status_code=302)
            resp.set_cookie("session_id", token, httponly=True, samesite="lax", max_age=86400)
            return resp
    except Exception as e:
        print(f"Supabase auth fallback: {e}")

    # Fallback to local users
    user = USERS.get(username)
    if not user or user["password"] != password:
        return templates.TemplateResponse(request, "login.html",
            {"error": "Invalid username or password."}, status_code=401)
    session_id = str(uuid.uuid4())
    sessions[session_id] = {"username": username, "role": user["role"], "name": user["name"]}
    token = signer.dumps(session_id)
    dest  = "/user" if user["role"] == "user" else "/dashboard"
    resp  = RedirectResponse(dest, status_code=302)
    resp.set_cookie("session_id", token, httponly=True, samesite="lax", max_age=86400)
    return resp


@app.post("/logout")
async def logout(request: Request):
    token = request.cookies.get("session_id")
    if token:
        try:
            session_id = signer.loads(token)
            sessions.pop(session_id, None)
        except BadSignature:
            pass
    resp = RedirectResponse("/", status_code=302)
    resp.delete_cookie("session_id")
    return resp


# ── Pages ─────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Public homepage — redirect to correct portal if already logged in."""
    session = get_session(request)
    if session:
        dest = "/user" if session["role"] == "user" else "/dashboard"
        return RedirectResponse(dest, status_code=302)
    return templates.TemplateResponse(request, "home.html", {})


@app.get("/dashboard")
async def dashboard_redirect(request: Request):
    """Redirect base dashboard to the default filtered view (/dashboard/overview)."""
    return RedirectResponse("/dashboard/overview", status_code=302)


@app.get("/dashboard/{tab}", response_class=HTMLResponse)
async def dashboard_tab(request: Request, tab: str):
    """Render dashboard filtered by tab. Tabs: all, high, pending, customer, decided"""
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    if session["role"] == "user":
        return RedirectResponse("/user", status_code=302)

    all_txns = get_all_transactions()
    stats = {
        "total":    len(all_txns),
        "high":     sum(1 for t in all_txns if t["risk_score"] >= 0.75),
        "medium":   sum(1 for t in all_txns if 0.45 <= t["risk_score"] < 0.75),
        "pending":  sum(1 for t in all_txns if t["decision"] == "pending"),
        "customer": sum(1 for t in all_txns if t.get("submitted_by_user")),
    }

    def matches_tab(t, tab):
        rl = risk_level(t["risk_score"])
        if tab == 'all' or tab == 'overview':
            return True
        if tab == 'high':
            return rl == 'high'
        if tab == 'pending':
            return t.get('decision') == 'pending'
        if tab == 'customer':
            return bool(t.get('submitted_by_user'))
        if tab == 'decided':
            return t.get('decision') != 'pending'
        return True

    txns_with_level = [
        {**t, "risk_level": risk_level(t["risk_score"])}
        for t in all_txns
        if matches_tab(t, tab)
    ]

    return templates.TemplateResponse(request, "dashboard.html", {
        "session":      session,
        "transactions": txns_with_level,
        "stats":        stats,
        "active_tab":   tab,
    })


@app.get("/api/stats")
async def api_stats(request: Request):
    """Return simple dashboard counts for live updates."""
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    all_txns = get_all_transactions()
    stats = {
        "total":    len(all_txns),
        "high":     sum(1 for t in all_txns if t["risk_score"] >= 0.75),
        "medium":   sum(1 for t in all_txns if 0.45 <= t["risk_score"] < 0.75),
        "pending":  sum(1 for t in all_txns if t["decision"] == "pending"),
        "customer": sum(1 for t in all_txns if t.get("submitted_by_user")),
    }
    return JSONResponse(stats)


@app.get("/user", response_class=HTMLResponse)
async def user_portal(request: Request):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    if session["role"] != "user":
        return RedirectResponse("/dashboard", status_code=302)

    username = session["username"]
    account  = {**USER_ACCOUNTS[username], "name": session["name"]}
    now      = datetime.now()

    # My transfers enriched with cooling info
    all_txns = get_all_transactions()
    my_transfers = [
        enrich_transfer(t, now)
        for t in all_txns
        if t.get("submitted_by_user") == username
    ]
    pending_amount = sum(
        t["amount"] for t in my_transfers
        if t["decision"] == "pending" and t.get("family_approval_status") != "rejected"
    )

    # Transactions where THIS user is the family approver
    family_approvals = [
        enrich_transfer(t, now)
        for t in all_txns
        if t.get("family_approver") == username
        and t.get("family_approval_status") == "pending"
    ]

    return templates.TemplateResponse(request, "user_portal.html", {
        "session":          session,
        "account":          account,
        "my_transfers":     my_transfers,
        "pending_amount":   pending_amount,
        "family_approvals": family_approvals,
        "FAMILY_NAMES":     FAMILY_NAMES,
        "FAMILY_RELATIONS": FAMILY_RELATIONS,
    })


@app.get("/transaction/{txn_id}", response_class=HTMLResponse)
async def transaction_detail(request: Request, txn_id: str):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    txn = get_transaction(txn_id)
    if not txn:
        return JSONResponse({"error": "Transaction not found", "txn_id": txn_id}, status_code=404)

    # Investigation Copilot steps for this pattern
    copilot_steps = get_copilot_steps(txn.get("pattern", ""))

    # Fraud Impact Calculator data
    fraud_rate = txn.get("comparable_fraud_rate", 0.5)
    amount = txn.get("amount", 0)
    impact = {
        "potential_loss": round(amount, 2),
        "expected_loss": round(amount * fraud_rate, 2),
        "false_positive_cost": 120,  # avg investigation cost
        "fraud_rate_pct": round(fraud_rate * 100),
        "net_save": round(amount * fraud_rate - 120, 2),
    }

    # Model Confidence: based on SHAP signal strength
    fi = txn.get("feature_importances", {})
    pos_signals = sum(1 for v in fi.values() if v > 0.05)
    max_signal = max(abs(v) for v in fi.values()) if fi else 0
    if pos_signals >= 4 and max_signal >= 0.15:
        confidence = {"level": "high", "label": "High Confidence", "desc": "Multiple strong signals align"}
    elif pos_signals >= 2 or max_signal >= 0.10:
        confidence = {"level": "medium", "label": "Moderate Confidence", "desc": "Some signals present but mixed"}
    else:
        confidence = {"level": "low", "label": "Low Confidence", "desc": "Weak or conflicting signals"}

    return templates.TemplateResponse(request, "transaction.html", {
        "session":        session,
        "txn":            {**txn, "risk_level": risk_level(txn["risk_score"])},
        "copilot_steps":  copilot_steps,
        "impact":         impact,
        "confidence":     confidence,
    })


# ── AI / RAG ENGINE ──────────────────────────────────────────────────────────
grok_client: Optional[OpenAI] = None
if GROK_API_KEY:
    grok_client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=GROK_API_KEY)
rag_engine = FraudRAG(LIVE_DOCUMENTS)
rag_engine.fit(LIVE_DOCUMENTS)


# ── API ───────────────────────────────────────────────────────────────────────

@app.post("/api/explain/{txn_id}")
async def explain_transaction(txn_id: str, request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    if not grok_client:
        return JSONResponse({"explanation": "⚠️ GROK_API_KEY not configured.", "error": True})

    fi        = txn["feature_importances"]
    fi_sorted = sorted(fi.items(), key=lambda x: abs(x[1]), reverse=True)
    fi_lines  = "\n".join(
        f"  • {k.replace('_', ' ').title()}: "
        f"{'↑' if v > 0 else '↓'} {abs(v):.3f} "
        f"({'raises' if v > 0 else 'lowers'} fraud probability)"
        for k, v in fi_sorted
    )

    # ── RAG: retrieve relevant knowledge-base documents ──────────────────────
    rag_query    = rag_engine.build_query(txn)
    retrieved    = rag_engine.retrieve(rag_query, top_k=3)
    rag_context  = rag_engine.format_context_for_prompt(retrieved)

    prompt = f"""You are a fraud analyst trainer helping a junior analyst understand a flagged transaction.

TRANSACTION:
- ID: {txn['id']}  |  Amount: £{txn['amount']:,.2f}
- Merchant: {txn['merchant']} ({txn['merchant_type'].replace('_', ' ')})
- Timestamp: {txn['timestamp']}  (hour {txn['time_of_day']:02d}:00)
- Model risk score: {txn['risk_score']:.0%}
- Account age: {txn['account_age_days']} days  |  Device age: {txn['device_age_days']} days
- Credit score: {txn['credit_score']}
- Transactions in last hour: {txn['num_transactions_1h']}
- Distance from home: {txn['distance_from_home_km']} km
- New beneficiary: {'Yes' if txn['is_new_beneficiary'] else 'No'}
- Country risk score: {txn['country_risk_score']:.2f} / 1.00
- Family approval: {txn.get('family_approval_status', 'N/A')}

SHAP FEATURE IMPORTANCES (what drove the model's score):
{fi_lines}

HISTORICAL CONTEXT:
- Similar past cases: {txn['similar_cases']}
- Fraud rate among similar patterns: {txn['comparable_fraud_rate']:.0%}
{rag_context}
Write a plain-language explanation with exactly these four sections (bold headers):

**Why This Was Flagged**
Top 3 risk factors in simple, specific terms — reference the retrieved case studies and patterns where relevant.

**What Makes This Suspicious**
Compare to normal transaction behaviour vs. what we see here. Cite specific patterns from the knowledge base if applicable.

**What to Verify**
Give the analyst 2–3 concrete, actionable checks drawn from the investigation playbooks in the retrieved context.

**Historical Context**
Interpret the comparable case stats and link to similar cases from the retrieved knowledge base.

Rules: under 380 words total, no jargon, conversational tone, ground your response in the retrieved context, do NOT make the final call for the analyst."""

    try:
        resp = grok_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=800,
            messages=[
                {"role": "system", "content": "You are an expert fraud analyst trainer with access to a fraud knowledge base. Ground your explanations in the retrieved case studies and regulatory guidance. Write clearly for junior analysts."},
                {"role": "user",   "content": prompt},
            ],
        )
        # Return explanation + retrieved docs for UI display
        retrieved_for_ui = [
            {
                "title":      d["title"],
                "category":   d["category"],
                "similarity": d["similarity"],
                "excerpt":    d["content"][:220] + "…" if len(d["content"]) > 220 else d["content"],
                "tags":       d.get("tags", [])[:3],
                "outcome":    d.get("outcome"),
            }
            for d in retrieved
        ]
        return JSONResponse({
            "explanation":   resp.choices[0].message.content,
            "retrieved_docs": retrieved_for_ui,
            "rag_query":     rag_query,
            "error":         False,
        })
    except Exception as exc:
        return JSONResponse({"explanation": f"Error from Groq API: {exc}", "retrieved_docs": [], "error": True})


@app.post("/api/transactions")
async def create_transaction(request: Request):
    """Analyst simulate-transaction endpoint."""
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    body = await request.json()

    cardholder          = str(body.get("cardholder", "Unknown")).strip() or "Unknown"
    amount              = float(body.get("amount", 100))
    merchant            = str(body.get("merchant", "Unknown Merchant")).strip()
    merchant_type       = str(body.get("merchant_type", "retail"))
    time_of_day         = int(body.get("time_of_day", 12))
    account_age_days    = int(body.get("account_age_days", 365))
    device_age_days     = int(body.get("device_age_days", 180))
    credit_score        = int(body.get("credit_score", 700))
    num_transactions_1h = int(body.get("num_transactions_1h", 1))
    distance_from_home_km = float(body.get("distance_from_home_km", 0))
    is_new_beneficiary  = bool(body.get("is_new_beneficiary", False))
    country_risk_score  = round(float(body.get("country_risk_score", 0.2)), 2)

    data = {
        "num_transactions_1h":   num_transactions_1h,
        "device_age_days":       device_age_days,
        "is_new_beneficiary":    is_new_beneficiary,
        "distance_from_home_km": distance_from_home_km,
        "time_of_day":           time_of_day,
        "country_risk_score":    country_risk_score,
        "account_age_days":      account_age_days,
        "credit_score":          credit_score,
        "amount":                amount,
    }
    risk_score, fi, pattern, comp_fraud_rate, sim_cases = compute_risk(data)

    # ML Score
    ml_score = get_ml_probability(
        fraudlens_model,
        {
            **data,
            "merchant_type": merchant_type
        }
    )

    # Hybrid Score
    final_score = calculate_hybrid_score(
        risk_score,
        ml_score
    )

    print(f"[BEHAVIOR] {risk_score}")
    print(f"[ML] {ml_score}")
    print(f"[FINAL] {final_score}")

    all_txns = get_all_transactions()
    seq       = len(all_txns) + 1
    txn_id    = f"TXN-SIM-{seq:03d}"
    now       = datetime.now()
    now       = now.replace(hour=time_of_day)
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    txn = {
        "id": txn_id, "amount": amount, "merchant": merchant,
        "merchant_type": merchant_type, "cardholder": cardholder,
        "timestamp": timestamp, "time_of_day": time_of_day,
        "account_age_days": account_age_days, "device_age_days": device_age_days,
        "credit_score": credit_score, "num_transactions_1h": num_transactions_1h,
        "distance_from_home_km": distance_from_home_km,
        "is_new_beneficiary": is_new_beneficiary,
        "country_risk_score": country_risk_score,
        "risk_score": final_score, "decision": "pending",
        "decided_by": None, "decided_at": None,
        "comparable_fraud_rate": comp_fraud_rate, "similar_cases": sim_cases,
        "pattern": pattern, "feature_importances": fi,
        "created_by": get_user_uuid(session["username"]),
    }
    save_transaction(txn)
    return JSONResponse({
        "id": txn_id,
        "risk_score": final_score,
        "behavior_score": risk_score,
        "ml_score": round(ml_score, 4),
        "pattern": pattern
    })


@app.post("/api/user/transfer")
async def user_transfer(request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    if session["role"] != "user":
        raise HTTPException(status_code=403)
    username = session["username"]
    account  = USER_ACCOUNTS.get(username)
    if not account:
        raise HTTPException(status_code=404)

    body       = await request.json()
    recipient  = str(body.get("recipient", "Unknown")).strip() or "Unknown"
    amount     = float(body.get("amount", 10))
    xfer_type  = str(body.get("transfer_type", "bank_transfer"))
    reference  = str(body.get("reference", "")).strip()

    intl_types   = {"international_wire", "cryptocurrency"}
    country_risk = 0.55 if xfer_type in intl_types else 0.18
    distance_km  = 3800.0 if xfer_type in intl_types else 5.0

    now           = datetime.now()
    cooling_mins  = RBI_COOLING_MINUTES.get(xfer_type, 30)
    cooling_until = (now + timedelta(minutes=cooling_mins)).strftime("%Y-%m-%d %H:%M:%S")

    # Velocity: count recent transfers by this user in last hour
    all_txns = get_all_transactions()
    recent_count = sum(
        1 for t in all_txns
        if t.get("submitted_by_user") == username
        and (now - datetime.strptime(t["timestamp"], "%Y-%m-%d %H:%M:%S")).total_seconds() < 3600
    )
    num_transactions_1h = recent_count + 1

    data = {
        "num_transactions_1h":   num_transactions_1h,
        "device_age_days":       account["device_age_days"],
        "is_new_beneficiary":    True,
        "distance_from_home_km": distance_km,
        "time_of_day":           now.hour,
        "country_risk_score":    country_risk,
        "account_age_days":      account["account_age_days"],
        "credit_score":          account["credit_score"],
        "amount":                amount,
    }
    risk_score, fi, pattern, comp_fraud_rate, sim_cases = compute_risk(data)
    # ML Score
    ml_score = get_ml_probability(
        fraudlens_model,
        {
            **data,
            "merchant_type": xfer_type
        }
    )

    # Hybrid Score
    final_score = calculate_hybrid_score(
        risk_score,
        ml_score
    )

    print(f"[USER BEHAVIOR] {risk_score}")
    print(f"[USER ML] {ml_score}")
    print(f"[USER FINAL] {final_score}")

    seq    = len(all_txns) + 1
    txn_id = f"TXN-USR-{seq:03d}"
    merchant_label = recipient + (f" — {reference}" if reference else "")

    # Family Guardian: large transfers need family member approval
    family_approver         = FAMILY_LINKS.get(username)
    requires_family         = bool(family_approver and amount >= FAMILY_APPROVAL_THRESHOLD)

    txn = {
        "id":                     txn_id,
        "amount":                 amount,
        "merchant":               merchant_label,
        "merchant_type":          xfer_type,
        "cardholder":             session["name"],
        "timestamp":              now.strftime("%Y-%m-%d %H:%M:%S"),
        "time_of_day":            now.hour,
        "account_age_days":       account["account_age_days"],
        "device_age_days":        account["device_age_days"],
        "credit_score":           account["credit_score"],
        "num_transactions_1h":    num_transactions_1h,
        "distance_from_home_km":  distance_km,
        "is_new_beneficiary":     True,
        "country_risk_score":     country_risk,
        "risk_score":             final_score,
        "decision":               "pending",
        "decided_by":             None,
        "decided_at":             None,
        "comparable_fraud_rate":  comp_fraud_rate,
        "similar_cases":          sim_cases,
        "pattern":                pattern,
        "feature_importances":    fi,
        "submitted_by_user":      get_user_uuid(username),
        "created_by":             get_user_uuid(username),
        # RBI cooling
        "cooling_until":          cooling_until,
        "cooling_minutes":        cooling_mins,
        # Family Guardian
        "requires_family_approval": requires_family,
        "family_approval_status":   "pending" if requires_family else None,
        "family_approver":          get_user_uuid(family_approver) if requires_family and family_approver else None,
        "family_approved_by":       None,
        "family_approved_at":       None,
    }
    save_transaction(txn)

    return JSONResponse({
        "id":                     txn_id,
        "amount":                 amount,
        "risk_score":             final_score,
        "pattern":                pattern,
        "cooling_minutes":        cooling_mins,
        "requires_family_approval": requires_family,
    })


@app.post("/api/family/{txn_id}/approve")
async def family_approve(txn_id: str, request: Request):
    session = get_session(request)
    if not session or session["role"] != "user":
        raise HTTPException(status_code=401)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    if txn.get("family_approver") != session["username"]:
        raise HTTPException(status_code=403, detail="Not the designated approver")
    txn["family_approval_status"] = "approved"
    txn["family_approved_by"]     = session["username"]
    txn["family_approved_at"]     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    save_transaction(txn)
    return JSONResponse({"success": True})


@app.post("/api/family/{txn_id}/reject")
async def family_reject(txn_id: str, request: Request):
    session = get_session(request)
    if not session or session["role"] != "user":
        raise HTTPException(status_code=401)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    if txn.get("family_approver") != session["username"]:
        raise HTTPException(status_code=403, detail="Not the designated approver")
    txn["family_approval_status"] = "rejected"
    txn["family_approved_by"]     = session["username"]
    txn["family_approved_at"]     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txn["decision"]               = "rejected_family"
    save_transaction(txn)
    return JSONResponse({"success": True})


@app.post("/api/transactions/{txn_id}/decision")
async def record_decision(txn_id: str, request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    body     = await request.json()
    decision = body.get("decision")
    if decision not in ("legitimate", "suspicious", "escalate"):
        raise HTTPException(status_code=400, detail="Invalid decision value")
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    txn["decision"]    = decision
    txn["decided_by"]  = get_user_uuid(session["username"])
    txn["decided_at"]  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Feature #06: Analyst Decision Rationale
    txn["rationale"] = {
        "key_signals":    body.get("key_signals", ""),
        "disagreement":   body.get("disagreement", ""),
        "additional_checks": body.get("additional_checks", ""),
    }
    save_transaction(txn)
    return JSONResponse({"success": True, "decision": decision, "decided_by": session["name"]})


# ── Feature #09: Fraud Pattern Tip Feed ───────────────────────────────────────
@app.get("/api/pattern-feed")
async def pattern_feed(request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    from collections import Counter
    all_txns = get_all_transactions()
    patterns = Counter(t.get("pattern", "Unknown") for t in all_txns)
    pending_patterns = Counter(
        t.get("pattern", "Unknown") for t in all_txns if t["decision"] == "pending"
    )
    high_risk_count = sum(1 for t in all_txns if t["risk_score"] >= 0.75 and t["decision"] == "pending")
    feed = [
        {"pattern": p, "total": patterns[p], "pending": pending_patterns.get(p, 0)}
        for p in sorted(patterns, key=patterns.get, reverse=True)
    ]
    return JSONResponse({"feed": feed, "high_risk_pending": high_risk_count})


# ── Feature #14: Fraud Pattern Encyclopedia ───────────────────────────────────
@app.get("/encyclopedia", response_class=HTMLResponse)
async def encyclopedia(request: Request):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    return templates.TemplateResponse(request, "encyclopedia.html", {
        "session":   session,
        "documents": LIVE_DOCUMENTS,
    })


# ── Feature Admin CRUD: Knowledge Base ────────────────────────────────────────
@app.get("/admin/kb", response_class=HTMLResponse)
async def admin_kb_page(request: Request):
    session = get_session(request)
    if not session or session.get("role") not in ("admin", "senior"):
        return RedirectResponse("/dashboard", status_code=302)
    return templates.TemplateResponse(request, "admin_kb.html", {
        "session": session,
        "documents": LIVE_DOCUMENTS,
    })

@app.post("/api/kb/documents")
async def create_kb_doc(request: Request):
    session = get_session(request)
    if not session or session.get("role") not in ("admin", "senior"):
        raise HTTPException(status_code=403)
    doc = await request.json()
    doc["id"] = f"doc-{uuid.uuid4().hex[:8]}"
    if "tags" in doc and isinstance(doc["tags"], str):
        doc["tags"] = [t.strip() for t in doc["tags"].split(",") if t.strip()]
    LIVE_DOCUMENTS.insert(0, doc)
    save_documents(LIVE_DOCUMENTS)
    rag_engine.fit(LIVE_DOCUMENTS)  # Refit dynamic RAG
    return JSONResponse({"success": True, "id": doc["id"]})

@app.put("/api/kb/documents/{doc_id}")
async def update_kb_doc(doc_id: str, request: Request):
    session = get_session(request)
    if not session or session.get("role") not in ("admin", "senior"):
        raise HTTPException(status_code=403)
    updates = await request.json()
    if "tags" in updates and isinstance(updates["tags"], str):
        updates["tags"] = [t.strip() for t in updates["tags"].split(",") if t.strip()]
    
    for i, doc in enumerate(LIVE_DOCUMENTS):
        if doc.get("id") == doc_id:
            LIVE_DOCUMENTS[i].update(updates)
            save_documents(LIVE_DOCUMENTS)
            rag_engine.fit(LIVE_DOCUMENTS)
            return JSONResponse({"success": True})
    raise HTTPException(status_code=404)

@app.delete("/api/kb/documents/{doc_id}")
async def delete_kb_doc(doc_id: str, request: Request):
    session = get_session(request)
    if not session or session.get("role") not in ("admin", "senior"):
        raise HTTPException(status_code=403)
    global LIVE_DOCUMENTS
    initial_len = len(LIVE_DOCUMENTS)
    LIVE_DOCUMENTS[:] = [d for d in LIVE_DOCUMENTS if d.get("id") != doc_id]
    if len(LIVE_DOCUMENTS) < initial_len:
        save_documents(LIVE_DOCUMENTS)
        rag_engine.fit(LIVE_DOCUMENTS)
        return JSONResponse({"success": True})
    raise HTTPException(status_code=404)


@app.delete("/api/transactions/{txn_id}")
async def delete_transaction(txn_id: str, request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    # Allow analysts and seniors to delete, or the creator of the txn
    if session["role"] not in ("analyst", "senior") and session["username"] != txn.get("created_by"):
        raise HTTPException(status_code=403)
    delete_transaction_record(txn_id)
    return JSONResponse({"success": True})
