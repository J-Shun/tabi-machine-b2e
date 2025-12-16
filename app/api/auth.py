from fastapi import APIRouter, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, RegisterRequest
from app.utils.line import get_line_profile

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer(auto_error=False)

@router.post("/check-member")
def check_member(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    if credentials is None:
        return {"status": "AUTH_ERROR", "reason": "NO_AUTH_HEADER"}
                
    access_token = credentials.credentials

    # 驗證 LINE token
    profile = get_line_profile(access_token)
    if not profile:
        return {"status": "AUTH_ERROR", "reason": "INVALID_TOKEN"}

    line_user_id = profile["userId"]

    # 查詢會員
    user = db.query(User).filter(User.user_id == line_user_id).first()

    if not user:
        return {"status": "NEED_REGISTER"}
    
    # 已是會員，更新最後登入時間
    user.last_login_at = datetime.utcnow()
    db.commit()

    return {
        "status": "OK",
        "user": UserResponse.model_validate(user),
    }

@router.post("/register")
def register_member(
    payload: RegisterRequest,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    if not credentials:
        return {"status": "AUTH_ERROR", "reason": "NO_AUTH_HEADER"}
    
    nickname = payload.nickname.strip()
    if not payload.nickname:
        return {"status": "INVALID_NICKNAME"}
    
    access_token = credentials.credentials
    profile = get_line_profile(access_token)

    if not profile:
        return {"status": "AUTH_ERROR", "reason": "INVALID_TOKEN"}
    
    line_user_id = profile["userId"]

    # 檢查是否已註冊
    existing_user = db.query(User).filter(User.user_id == line_user_id).first()
    if existing_user:
        return {"status": "ALREADY_REGISTERED"}
    
    now = datetime.utcnow()

    new_user = User(
        user_id=line_user_id,
        nickname=nickname,
        created_at=now,
        last_login_at=now
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "status": "OK",
        "user": UserResponse.model_validate(new_user),
    }