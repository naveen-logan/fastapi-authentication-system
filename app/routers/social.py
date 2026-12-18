from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.oauth import oauth
from app.security import create_access_token, create_temp_token

router = APIRouter(prefix="/auth/google", tags=["Social Login"])

@router.get("/login")
async def google_login(request: Request):
    redirect_uri = str(request.url_for("google_callback"))
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/callback", name="google_callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception:
        raise HTTPException(status_code=400, detail="Google login failed")

    info = token.get("userinfo")
    if not info or not info.get("email") or not info.get("email_verified"):
        raise HTTPException(status_code=400, detail="Google email not verified")

    email = info["email"]
    user = db.query(User).filter(User.email == email).first()

    if user is None:
        user = User(
            email=email,
            full_name=info.get("name"),
            hashed_password=None,
            auth_provider="google",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    if user.is_2fa_enabled:
        temp = create_temp_token({"sub": user.email})
        return {"access_token": temp, "token_type": "bearer", "requires_2fa": True}

    access = create_access_token({"sub": user.email})
    return {"access_token": access, "token_type": "bearer"}