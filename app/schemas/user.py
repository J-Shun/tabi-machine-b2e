from pydantic import BaseModel, Field
from datetime import datetime

class UserResponse(BaseModel):
    user_id: str
    nickname: str
    created_at: datetime
    last_login_at: datetime

    class Config:
        from_attributes = True

class RegisterRequest(BaseModel):
    nickname: str = Field(..., min_length=1, max_length=30)