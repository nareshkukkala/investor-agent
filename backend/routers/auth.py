# backend/routers/auth.py
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.requests_client import OAuth2Session
from jose import jwt
from config import settings
from dependencies import get_db, get_current_user
from models import User
from schemas import UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
REDIRECT_URI = f"{settings.backend_url}/auth/google/callback"

def create_jwt(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(days=30),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")

@router.get("/google")
def google_login():
    state = secrets.token_urlsafe(16)
    client = OAuth2Session(settings.google_client_id, redirect_uri=REDIRECT_URI)
    uri, _ = client.create_authorization_url(
        GOOGLE_AUTH_URL,
        scope="openid email profile",
        state=state,
    )
    resp = RedirectResponse(uri, status_code=302)
    resp.set_cookie("oauth_state", state, httponly=True, samesite="lax", max_age=300, secure=settings.cookie_secure)
    return resp

@router.get("/google/callback")
def google_callback(code: str, state: str, request: Request, db: Session = Depends(get_db)):
    stored_state = request.cookies.get("oauth_state")
    if not stored_state or stored_state != state:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    client = OAuth2Session(settings.google_client_id, settings.google_client_secret, redirect_uri=REDIRECT_URI)
    token = client.fetch_token(GOOGLE_TOKEN_URL, code=code)
    resp = client.get(GOOGLE_USERINFO_URL)
    if not resp.ok:
        raise HTTPException(status_code=502, detail="Failed to fetch user info from Google")
    info = resp.json()
    if not info.get("sub") or not info.get("email"):
        raise HTTPException(status_code=400, detail="Incomplete user info from Google")

    user = db.query(User).filter(User.google_id == info["sub"]).first()
    if not user:
        user = User(
            email=info["email"],
            name=info["name"],
            google_id=info["sub"],
            avatar_url=info.get("picture"),
        )
        db.add(user)
    else:
        user.name = info["name"]
        user.avatar_url = info.get("picture")
    db.commit()
    db.refresh(user)

    token_str = create_jwt(str(user.id))
    response = RedirectResponse(url=f"{settings.frontend_url}/")
    response.set_cookie(
        "access_token",
        token_str,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
    )
    return response

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/logout")
def logout():
    response = RedirectResponse(url=f"{settings.frontend_url}/login")
    response.delete_cookie("access_token")
    return response
