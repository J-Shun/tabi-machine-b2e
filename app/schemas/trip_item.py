from datetime import date
from uuid import UUID
from pydantic import BaseModel

class TripItemCreate(BaseModel):
  trip_id: UUID
  date: date
  type: str
  title: str
  notes: str | None = None
  location: str | None = None

class TripItemResponse(BaseModel):
  id: UUID
  trip_id: UUID
  date: date
  sort_order: int
  type: str
  title: str
  notes: str | None
  location: str | None

  class Config:
    from_attributes = True