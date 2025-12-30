from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.auth.token import create_access_token, create_refresh_token, hash_refresh_token

from app.database import get_db
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.schemas.auth import CheckMemberRequest, RefreshTokenRequest, TokenResponse
from app.schemas.user import UserResponse, RegisterRequest
from app.utils.line import get_line_profile
from app.config import REFRESH_TOKEN_EXPIRE_DAYS

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer(auto_error=False)

@router.post("/check-member")
def check_member(
    payload: CheckMemberRequest,
    db: Session = Depends(get_db),
):
    # 驗證 LINE token
    profile = get_line_profile(payload.liff_access_token)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="INVALID_TOKEN"
        )

    line_user_id = profile["userId"]

    # 查詢會員
    user = db.query(User).filter(User.user_id == line_user_id).first()
    if not user:
        return {"status": "NEED_REGISTER"}
    
    # 已是會員，更新最後登入時間
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    # 產生 access token
    access_token = create_access_token(
        payload={
            "sub": str(line_user_id),
        }
    )

    # 產生 refresh token
    refresh_token = create_refresh_token()

    # 儲存 hashed refresh token 至資料庫
    refresh_token_record = RefreshToken(
        user_id=line_user_id,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=datetime.now(timezone.utc) + timedelta(days=int(REFRESH_TOKEN_EXPIRE_DAYS)),
    )

    db.add(refresh_token_record)
    db.commit()

    return {
        "status": "OK",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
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

@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    token_hash = hash_refresh_token(payload.refresh_token)

    db_token = (
        db.query(RefreshToken)
        .filter(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > now,
        )
        .first()
    )

    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="INVALID_REFRESH_TOKEN"
        )
    
    user_id = db_token.user_id

    # rotation
    db_token.revoked_at = now

    new_refresh_token = create_refresh_token()
    new_refresh_token_hash = hash_refresh_token(new_refresh_token)

    new_db_token = RefreshToken(
        user_id=user_id,
        token_hash=new_refresh_token_hash,
        expires_at=now + timedelta(days=int(REFRESH_TOKEN_EXPIRE_DAYS)),
    )

    db.add(new_db_token)

    access_token = create_access_token({"sub": str(user_id)})

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="REFRESH_TOKEN_FAILED"
        )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
    )