from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from typing import List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.trip import Trip
from app.models.trip_item import TripItem
from app.schemas.trip_item import TripItemCreate, TripItemResponse, TripItemReorderRequest, TripItemUpdateRequest
from app.deps.trip import get_owned_trip

from app.deps.trip_item import get_owned_trip_item

security = HTTPBearer()
router = APIRouter(prefix="/trip_items", tags=["trip_items"])

@router.post("", response_model=TripItemResponse)
def create_trip_item(
    payload: TripItemCreate,
    trip: Trip = Depends(get_owned_trip),
    db: Session = Depends(get_db),
):    
    # 計算 sort_order
    max_order = (
        db.query(func.max(TripItem.sort_order))
        .filter(
            TripItem.trip_id == trip.id,
            TripItem.date == payload.date,
        )
        .scalar()
    )

    next_order = (max_order or 0) + 1

    # 建立 TripItem
    item = TripItem(
        trip_id=payload.trip_id,
        date=payload.date,
        sort_order=next_order,
        type=payload.type,
        title=payload.title,
        notes=payload.notes,
        location=payload.location,
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item

@router.get("", response_model=List[TripItemResponse])
def get_trip_items(
    trip: Trip = Depends(get_owned_trip),
    db: Session = Depends(get_db),
):  
    items = (
        db.query(TripItem)
        .filter(TripItem.trip_id == trip.id)
        .order_by(
            TripItem.date.asc(),
            TripItem.sort_order.asc(),
        )
        .all()
    )

    return items

@router.put("/reorder")
def reorder_trip_items(
    payload: TripItemReorderRequest,
    trip: Trip = Depends(get_owned_trip),
    db: Session = Depends(get_db),
):
    # 撈出所有 items (確保 id 合法並且屬於該 trip)
    db_items = (
        db.query(TripItem)
        .filter(
            TripItem.trip_id == trip.id,
            TripItem.id.in_([item.id for item in payload.items])
        )
        .all()
    )

    if len(db_items) != len(payload.items):
        raise HTTPException(status_code=400, detail="INVALID_TRIP_ITEM_IDS")
    
    # 建立 id → item map（O(1) 更新）
    db_item_map = {item.id: item for item in db_items}

    # Transaction 更新
    try:
        for item in payload.items:
            db_item = db_item_map[item.id]
            db_item.date = item.date
            db_item.sort_order = item.sort_order

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="REORDER_FAILED")
    
    return {"status": "success"}

@router.put("/{trip_item_id}", response_model=TripItemResponse)
def update_trip_item(
    payload: TripItemUpdateRequest,
    trip_item: TripItem = Depends(get_owned_trip_item),
    db: Session = Depends(get_db)
):
    if payload.title is not None:
        trip_item.title = payload.title

    if payload.type is not None:
        trip_item.type = payload.type

    if payload.location is not None:
        trip_item.location = payload.location
    
    if payload.notes is not None:
        trip_item.notes = payload.notes

    try:
        db.commit()
        db.refresh(trip_item)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="UPDATE_FAILED")
    
    return trip_item

@router.delete("/{trip_item_id}")
def delete_trip_item(
    trip_item: TripItem = Depends(get_owned_trip_item),
    db: Session =Depends(get_db)
):  
    try:
        db.delete(trip_item)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="DELETE_FAILED")
    
    return {"status": "success"}