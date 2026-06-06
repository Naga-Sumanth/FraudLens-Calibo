import os
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeSerializer, BadSignature
from openai import OpenAI

from data import TRANSACTIONS, get_transaction

SECRET_KEY = os.environ.get("SESSION_SECRET", "dev-fallback-key")
GROK_API_KEY = os.environ.get("GROK_API_KEY")

signer = URLSafeSerializer(SECRET_KEY, salt="session")
sessions: dict[str, dict] = {}

USERS = {
    "analyst":  {"password": "fraud2024",  "role": "analyst", "name": "Alex Chen"},
    "senior":   {"password": "senior2024", "role": "senior",  "name": "Dr. Priya Mehta"},
}

grok_client: Optional[OpenAI] = None
if GROK_API_KEY:
    grok_client = OpenAI(base_url="https://api.x.ai/v1", api_key=GROK_API_KEY)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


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
    if score >= 0.75:
        return "high"
    if score >= 0.45:
        return "medium"
    return "low"


# ── Auth ────────────────────────────────────────────────────────────────────

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if get_session(request):
        return RedirectResponse("/", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@app.post("/login")
async def login(request: Request,
                username: str = Form(...),
                password: str = Form(...)):
    user = USERS.get(username)
    if not user or user["password"] != password:
        return templates.TemplateResponse("login.html", {
            "request": request, "error": "Invalid username or password."
        }, status_code=401)
    session_id = str(uuid.uuid4())
    sessions[session_id] = {"username": username, "role": user["role"], "name": user["name"]}
    token = signer.dumps(session_id)
    resp = RedirectResponse("/", status_code=302)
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
    resp = RedirectResponse("/login", status_code=302)
    resp.delete_cookie("session_id")
    return resp


# ── Pages ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)

    stats = {
        "total":   len(TRANSACTIONS),
        "high":    sum(1 for t in TRANSACTIONS if t["risk_score"] >= 0.75),
        "medium":  sum(1 for t in TRANSACTIONS if 0.45 <= t["risk_score"] < 0.75),
        "pending": sum(1 for t in TRANSACTIONS if t["decision"] == "pending"),
    }
    txns_with_level = [{**t, "risk_level": risk_level(t["risk_score"])} for t in TRANSACTIONS]
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "session": session,
        "transactions": txns_with_level,
        "stats": stats,
    })


@app.get("/transaction/{txn_id}", response_class=HTMLResponse)
async def transaction_detail(request: Request, txn_id: str):
    session = get_session(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return templates.TemplateResponse("transaction.html", {
        "request": request,
        "session": session,
        "txn": {**txn, "risk_level": risk_level(txn["risk_score"])},
    })


# ── API ──────────────────────────────────────────────────────────────────────

@app.post("/api/explain/{txn_id}")
async def explain_transaction(txn_id: str, request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)

    if not grok_client:
        return JSONResponse({"explanation": "⚠️ GROK_API_KEY is not configured.", "error": True})

    fi = txn["feature_importances"]
    fi_sorted = sorted(fi.items(), key=lambda x: abs(x[1]), reverse=True)
    fi_lines = "\n".join(
        f"  • {k.replace('_', ' ').title()}: "
        f"{'↑' if v > 0 else '↓'} {abs(v):.3f} "
        f"({'raises' if v > 0 else 'lowers'} fraud probability)"
        for k, v in fi_sorted
    )

    prompt = f"""You are a fraud analyst trainer helping a junior analyst understand a flagged transaction.

TRANSACTION:
- ID: {txn['id']}  |  Amount: ${txn['amount']:,.2f}
- Merchant: {txn['merchant']} ({txn['merchant_type'].replace('_', ' ')})
- Timestamp: {txn['timestamp']}  (hour {txn['time_of_day']:02d}:00)
- Model risk score: {txn['risk_score']:.0%}
- Account age: {txn['account_age_days']} days  |  Device age: {txn['device_age_days']} days
- Credit score: {txn['credit_score']}
- Transactions in last hour: {txn['num_transactions_1h']}
- Distance from home: {txn['distance_from_home_km']} km
- New beneficiary: {'Yes' if txn['is_new_beneficiary'] else 'No'}
- Country risk score: {txn['country_risk_score']:.2f} / 1.00

SHAP FEATURE IMPORTANCES (what drove the model's score):
{fi_lines}

HISTORICAL CONTEXT:
- Similar past cases: {txn['similar_cases']}
- Fraud rate among similar patterns: {txn['comparable_fraud_rate']:.0%}

Write a plain-language explanation with exactly these four sections (use the bold headers):

**Why This Was Flagged**
Describe the top 3 risk factors in simple, specific terms — mention the actual numbers.

**What Makes This Suspicious**
Compare to what a normal transaction looks like vs. what we're seeing here.

**What to Verify**
Give the analyst 2–3 concrete things to check before deciding.

**Historical Context**
Interpret the comparable case stats — what does the {txn['comparable_fraud_rate']:.0%} fraud rate mean in practice?

Rules: under 320 words total, no jargon, conversational tone, do NOT make the final call for the analyst."""

    try:
        resp = grok_client.chat.completions.create(
            model="grok-3",
            max_tokens=700,
            messages=[
                {"role": "system", "content": "You are an expert fraud analyst trainer. Write clearly and specifically for junior analysts."},
                {"role": "user", "content": prompt},
            ],
        )
        return JSONResponse({"explanation": resp.choices[0].message.content, "error": False})
    except Exception as exc:
        return JSONResponse({"explanation": f"Error from Grok API: {exc}", "error": True})


@app.post("/api/transactions/{txn_id}/decision")
async def record_decision(txn_id: str, request: Request):
    session = get_session(request)
    if not session:
        raise HTTPException(status_code=401)
    body = await request.json()
    decision = body.get("decision")
    if decision not in ("legitimate", "suspicious", "escalate"):
        raise HTTPException(status_code=400, detail="Invalid decision value")
    txn = get_transaction(txn_id)
    if not txn:
        raise HTTPException(status_code=404)
    txn["decision"] = decision
    txn["decided_by"] = session["username"]
    txn["decided_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return JSONResponse({"success": True, "decision": decision, "decided_by": session["name"]})
