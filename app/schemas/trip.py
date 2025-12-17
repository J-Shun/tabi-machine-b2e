from datetime import date, datetime
from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional

class TripCreate(BaseModel):
    name: str = Field(..., max_length=100)
    start_date: date
    end_date: date
    cover_image_url: str | None = None

class TripResponse(BaseModel):
    id: UUID
    name: str
    start_date: date
    end_date: date
    cover_image_url: str | None
    is_public: bool
    created_at: datetime

    class Config:
        from_attributes = True

class TripUpdate(BaseModel):
    name: str = Field(..., max_length=100)
    start_date: date
    end_date: date
    cover_image_url: Optional[str] = None