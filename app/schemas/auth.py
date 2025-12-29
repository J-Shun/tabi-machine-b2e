from pydantic import BaseModel

class CheckMemberRequest(BaseModel):
    liff_access_token: str