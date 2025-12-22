from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.line import get_line_profile

security = HTTPBearer()

def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    access_token = credentials.credentials
    profile = get_line_profile(access_token)
    if not profile:
        raise HTTPException(status_code=401, detail="AUTH_ERROR")
    
    return profile["userId"]