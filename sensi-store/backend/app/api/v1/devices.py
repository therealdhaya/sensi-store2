from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database.connection import get_db
from backend.app.models.device import Device
from backend.app.schemas.device import DeviceResponse, BrandGroupResponse

router = APIRouter(prefix="/devices", tags=["devices"])

@router.get("", response_model=List[DeviceResponse])
def get_devices(os: Optional[str] = None, brand: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Device)
    if os:
        query = query.filter(Device.os == os.lower())
    if brand:
        query = query.filter(Device.brand.ilike(f"%{brand}%"))
    return query.order_by(Device.brand, Device.model).all()

@router.get("/brands")
def get_brands(os: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Device.brand, Device.os).distinct()
    if os:
        query = query.filter(Device.os == os.lower())
    rows = query.all()
    # Group unique brands
    brands = sorted(list(set(r[0] for r in rows)))
    return {"brands": brands}

@router.get("/{device_id}", response_model=DeviceResponse)
def get_device_by_id(device_id: str, db: Session = Depends(get_db)):
    dev = db.query(Device).filter(Device.id == device_id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found")
    return dev
