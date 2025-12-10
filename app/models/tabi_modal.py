from pydantic import BaseModel

class TabiRequest(BaseModel):
  text: str

class TabiResponse(BaseModel):
  reply: str