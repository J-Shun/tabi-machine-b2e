from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.trip import Trip
from app.deps.auth import get_current_user_id

def get_owned_trip(
    trip_id: UUID,
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> Trip:
    trip = (
        db.query(Trip)
        .filter(
            Trip.id == trip_id,
            Trip.user_id == line_user_id
        )
        .first()
    )

    if not trip:
        raise HTTPException(status_code=404, detail="TRIP_NOT_FOUND")

    return trip