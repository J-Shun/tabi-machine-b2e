from fastapi import APIRouter, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.utils.line_auth import verify_line_access_token

security = HTTPBearer(auto_error=False)

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/check-member")
def check_member(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    if credentials is None:
        return {"status": "AUTH_ERROR", "reason": "NO_AUTH_HEADER"}
                
    access_token = credentials.credentials

    # 驗證 LINE token
    line_profile = verify_line_access_token(access_token)
    if not line_profile:
        return {"status": "AUTH_ERROR"}

    line_user_id = line_profile["userId"]

    # 查詢會員
    user = db.query(User).filter(User.userId == line_user_id).first()

    if not user:
        return {"status": "NEED_REGISTER"}

    return {
        "status": "OK",
        "user": UserResponse.model_validate(user),
    }
