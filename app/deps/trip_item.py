from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.trip import Trip
from app.models.trip_item import TripItem
from app.deps.auth import get_current_user_id

def get_owned_trip_item(
    trip_item_id: UUID,
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> TripItem:
    trip_item = (
        db.query(TripItem)
        .join(Trip, Trip.id == TripItem.trip_id)
        .filter(
            TripItem.id == trip_item_id,
            Trip.user_id == line_user_id
        )
        .first()
    )

    if not trip_item:
        raise HTTPException(status_code=404, detail="TRIP_ITEM_NOT_FOUND")
    
    return trip_item