from pydantic import BaseModel
from typing import Optional, Dict, Any, List

class SensitivityConfig(BaseModel):
    general: int
    red_dot: int
    scope_2x: int
    scope_4x: int
    sniper_scope: int
    free_look: int
    dpi: int
    fire_button_size: int
    recommended_graphics: str = "Smooth"
    high_fps: str = "High"

class ProductBase(BaseModel):
    title: str
    slug: str
    description: str
    tier: str
    price_inr: int
    price_usd: int
    original_price_inr: Optional[int] = None
    sensitivity_config: SensitivityConfig
    version: str = "v1.0-OB46"

class ProductResponse(ProductBase):
    id: str
    rating: str
    review_count: int
    supported_devices: Optional[List[str]] = []

    class Config:
        orm_mode = True
        from_attributes = True
