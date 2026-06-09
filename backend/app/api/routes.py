from fastapi import APIRouter, Request, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from ..core.config import TEMPLATE_DIR, STATIC_DIR
from ..core.security import get_session, signin_user, signout_user
from ..services.rag import FraudRAG
from ..data.data import TRANSACTIONS, get_transaction, _txn_index, USER_ACCOUNTS
from ..data.knowledge_base import FRAUD_DOCUMENTS

router = APIRouter()
templates = Jinja2Templates(directory=TEMPLATE_DIR)

# Authentication routes
@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    session = get_session(request)
    if session:
        dest = "/user" if session["role"] == "user" else "/dashboard"
        return RedirectResponse(dest, status_code=302)
    return templates.TemplateResponse(request, "login.html", {"error": None})

@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    from ..core.security import create_session
    session_id = create_session(username, password)
    if not session_id:
        return templates.TemplateResponse(request, "login.html", {"error": "Invalid username or password."}, status_code=401)
    resp = RedirectResponse("/user" if USER_ACCOUNTS[username]["role"] == "user" else "/dashboard", status_code=302)
    resp.set_cookie("session_id", session_id, httponly=True, samesite="lax", max_age=86400)
    return resp

@router.post("/logout")
async def logout(request: Request):
    resp = signout_user(request)
    return resp

# Add more route definitions here (dashboard, user portal, API endpoints, etc.)
