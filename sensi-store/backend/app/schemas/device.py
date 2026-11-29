from pydantic import BaseModel
from typing import Optional, List

class DeviceBase(BaseModel):
    brand: str
    model: str
    os: str
    screen_hz: int = 60
    generation: Optional[str] = None

class DeviceResponse(DeviceBase):
    id: str

    class Config:
        orm_mode = True
        from_attributes = True

class BrandGroupResponse(BaseModel):
    brand: str
    os: str
    model_count: int
