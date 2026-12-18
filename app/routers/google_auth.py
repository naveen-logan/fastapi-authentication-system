
from fastapi import APIRouter, Request, Depends, HTTPException
from authlib.integrations.starlette_client import OAuth
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User
from app.security import create_access_token, create_temp_token

router = APIRouter(prefix="/auth/google", tags=["Google Login"])

oauth = OAuth()

oauth.register(
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile"
    }
)


@router.get("/login")
async def google_login(request: Request):
    redirect_uri = request.url_for("google_callback")
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/callback", name="google_callback")
async def google_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        token_data = await oauth.google.authorize_access_token(request)
        google_user = token_data.get("userinfo")

        if not google_user:
            raise HTTPException(
                status_code=400,
                detail="Could not get Google user information"
            )

        email = google_user.get("email")
        full_name = google_user.get("name")
        email_verified = google_user.get("email_verified")

        if not email or email_verified is not True:
            raise HTTPException(
                status_code=400,
                detail="Google email is not verified"
            )

        user = db.query(User).filter(User.email == email).first()

        if not user:
            user = User(
                email=email,
                full_name=full_name,
                hashed_password=None,
                auth_provider="google",
                role="user",
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="User account is inactive"
            )

        if user.is_2fa_enabled:
            jwt_token = create_temp_token({"sub": user.email})
            return {
                "access_token": jwt_token,
                "token_type": "bearer",
                "requires_2fa": True,
                "message": "Enter your authenticator code"
            }

        jwt_token = create_access_token({"sub": user.email})

        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "requires_2fa": False,
            "user": {
                "email": user.email,
                "full_name": user.full_name
            }
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Google login failed. Please try again."
        )
