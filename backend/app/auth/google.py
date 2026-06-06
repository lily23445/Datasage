from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from fastapi import HTTPException

from app.config import settings


def verify_google_token(token: str) -> dict:
    if not settings.google_client_id:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth not configured. Set GOOGLE_CLIENT_ID in .env",
        )
    try:
        info = id_token.verify_oauth2_token(
            token,
            google_requests.Request(),
            settings.google_client_id,
        )
        if info.get("iss") not in ("accounts.google.com", "https://accounts.google.com"):
            raise ValueError("Invalid issuer")
        return info
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid Google token") from exc
