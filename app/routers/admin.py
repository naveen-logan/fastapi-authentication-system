from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models import User
from app.schemas import UserOut

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users", response_model=list[UserOut])
def list_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    return db.query(User).all()