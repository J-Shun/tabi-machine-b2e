from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models.trip import Trip
from app.schemas.trip import TripCreate, TripResponse, TripUpdate
from app.utils.line import get_line_profile
from typing import List

from datetime import datetime, timezone

router = APIRouter(prefix="/trips", tags=["trips"])
security = HTTPBearer()

@router.post("", response_model=TripResponse)
def create_trip(
    payload: TripCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    access_token = credentials.credentials

    profile = get_line_profile(access_token)
    if not profile:
        return {"status": "AUTH_ERROR"}
    
    line_user_id = profile["userId"]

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
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    access_token = credentials.credentials

    profile = get_line_profile(access_token)
    if not profile:
        return {"status": "AUTHOR_ERROR"}

    line_user_id = profile["userId"]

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
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    access_token = credentials.credentials

    profile = get_line_profile(access_token)
    if not profile:
        return {"status": "AUTHOR_ERROR"}

    line_user_id = profile["userId"]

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
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    access_token = credentials.credentials

    profile = get_line_profile(access_token)
    if not profile:
        return {"status": "AUTHOR_ERROR"}
    
    line_user_id = profile["userId"]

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