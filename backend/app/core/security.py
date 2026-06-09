import os
import uuid
from datetime import datetime
from itsdangerous import URLSafeSerializer, BadSignature
from fastapi import Request, Response, HTTPException
from .config import ROOT_DIR

# Session handling
SECRET_KEY = os.environ.get("SESSION_SECRET", "dev-fallback-key")
signer = URLSafeSerializer(SECRET_KEY, salt="session")
sessions: dict[str, dict] = {}

def get_session(request: Request) -> dict | None:
    token = request.cookies.get("session_id")
    if not token:
        return None
    try:
        session_id = signer.loads(token)
        return sessions.get(session_id)
    except BadSignature:
        return None

def create_session(username: str, password: str) -> str | None:
    # Simple auth check against USERS defined elsewhere (import lazily)
    from ..api.routes import USERS  # avoid circular import by local import
    user = USERS.get(username)
    if not user or user["password"] != password:
        return None
    session_id = str(uuid.uuid4())
    sessions[session_id] = {"username": username, "role": user["role"], "name": user["name"]}
    return signer.dumps(session_id)

def signout_user(request: Request) -> Response:
    token = request.cookies.get("session_id")
    if token:
        try:
            session_id = signer.loads(token)
            sessions.pop(session_id, None)
        except BadSignature:
            pass
    resp = Response(status_code=302, headers={"location": "/"})
    resp.delete_cookie("session_id")
    return resp
