from datetime import date
from uuid import UUID
from pydantic import BaseModel
from typing import List, Optional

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

class TripItemReorderItem(BaseModel):
    id: UUID
    date: date
    sort_order: int

class TripItemReorderRequest(BaseModel):
    trip_id: UUID
    items: List[TripItemReorderItem]

class TripItemUpdateRequest(BaseModel):
    title: Optional[str] = None
    type: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None