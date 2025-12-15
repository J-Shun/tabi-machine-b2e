from pydantic import BaseModel
from datetime import datetime

class UserResponse(BaseModel):
    userId: str
    nickname: str
    created_at: datetime
    last_login_at: datetime

    class Config:
        from_attributes = True