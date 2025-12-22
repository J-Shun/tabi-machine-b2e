from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.trip import Trip
from app.schemas.trip import TripCreate, TripResponse, TripUpdate
from app.deps.auth import get_current_user_id
from typing import List

router = APIRouter(prefix="/trips", tags=["trips"])
security = HTTPBearer()

@router.post("", response_model=TripResponse)
def create_trip(
    payload: TripCreate,
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    trip = Trip(
        user_id=line_user_id,
        name=payload.name,
        start_date=payload.start_date,
        end_date=payload.end_date,
        cover_image_url=payload.cover_image_url,
        is_public=False,
    )

    db.add(trip)
    db.commit()
    db.refresh(trip)

    return trip

@router.get("", response_model=List[TripResponse])
def get_trips(
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    trips = (
        db.query(Trip)
        .filter(Trip.user_id == line_user_id)
        .order_by(Trip.created_at.desc())
        .all()
    )

    return trips

# 沒有 response_model？
@router.delete("/{trip_id}")
def delete_trip(
    trip_id: UUID,
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if not trip:
        raise HTTPException(status_code=404, detail="TRIP_NOT_FOUND")
    
    if trip.user_id != line_user_id:
        raise HTTPException(status_code=403, detail="FORBIDDEN")

    db.delete(trip)
    db.commit()

    return {"status": "SUCCESS"}

@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: UUID,
    payload: TripUpdate,
    line_user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()

    if not trip:
        raise HTTPException(status_code=404, detail="TRIP_NOT_FOUND")
    
    if trip.user_id != line_user_id:
        raise HTTPException(status_code=403, detail="FORBIDDEN")
    
    trip.name = payload.name
    trip.start_date = payload.start_date
    trip.end_date = payload.end_date
    trip.cover_image_url = payload.cover_image_url

    db.commit()
    db.refresh(trip)

    return trip