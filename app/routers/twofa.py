import pyotp
from fastapi import APIRouter, Depends, HTTPException
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import TwoFACode, TwoFAVerifyLogin, TwoFASetupOut, Token
from app.security import create_access_token

router = APIRouter(prefix="/auth/2fa", tags=["2FA"])

@router.post("/setup", response_model=TwoFASetupOut)
def setup_2fa(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.is_2fa_enabled:
        raise HTTPException(status_code=400, detail="2FA is already enabled")

    secret = pyotp.random_base32()
    current_user.totp_secret = secret
    db.commit()

    url = pyotp.TOTP(secret).provisioning_uri(
        name=current_user.email, issuer_name="Auth Project"
    )
    return {"secret": secret, "otpauth_url": url}


@router.post("/enable")
def enable_2fa(
    data: TwoFACode,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.totp_secret:
        raise HTTPException(
            status_code=400,
            detail="Run /auth/2fa/setup first"
        )

    totp = pyotp.TOTP(current_user.totp_secret)

    # Check code format
    if not data.code.isdigit() or len(data.code) != 6:
        raise HTTPException(
            status_code=400,
            detail="Code must contain exactly 6 digits"
        )

    # Verify current authenticator code
    if not totp.verify(data.code, valid_window=1):
        raise HTTPException(
            status_code=400,
            detail="Invalid code. Check your authenticator secret and phone time."
        )

    current_user.is_2fa_enabled = True
    db.commit()

    return {"message": "2FA enabled"}
