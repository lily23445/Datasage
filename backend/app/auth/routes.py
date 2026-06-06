from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.google import verify_google_token
from app.auth.jwt import create_access_token, get_current_user
from app.db.database import get_db
from app.db.models import User

router = APIRouter(prefix="/api/auth", tags=["auth"])


class GoogleAuthRequest(BaseModel):
    credential: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    picture: str | None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


@router.post("/google", response_model=AuthResponse)
def google_login(body: GoogleAuthRequest, db: Session = Depends(get_db)) -> AuthResponse:
    info = verify_google_token(body.credential)
    google_id = info["sub"]
    email = info.get("email", "")
    name = info.get("name", email.split("@")[0])
    picture = info.get("picture")

    user = db.query(User).filter(User.google_id == google_id).first()
    if not user:
        user = User(google_id=google_id, email=email, name=name, picture=picture)
        db.add(user)
    else:
        user.name = name
        user.picture = picture
        user.email = email
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return AuthResponse(
        access_token=token,
        user=UserResponse(
            id=user.id, email=user.email, name=user.name, picture=user.picture
        ),
    )


@router.get("/me", response_model=UserResponse | None)
def get_me(user: User | None = Depends(get_current_user)) -> UserResponse | None:
    if not user:
        return None
    return UserResponse(
        id=user.id, email=user.email, name=user.name, picture=user.picture
    )


@router.post("/logout")
def logout() -> dict:
    return {"ok": True}
