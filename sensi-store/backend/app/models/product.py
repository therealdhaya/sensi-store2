from sqlalchemy import Column, String, Integer, Text, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
import enum
from backend.app.models.base import BaseModel

class ProductTier(str, enum.Enum):
    BASIC = "basic"
    PRO = "pro"
    PREMIUM = "premium"

class Product(BaseModel):
    __tablename__ = "products"

    title = Column(String(255), nullable=False, index=True)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    tier = Column(String(32), default=ProductTier.PRO.value)
    
    # Prices in integer minor units (INR paise, USD cents)
    price_inr = Column(Integer, nullable=False) # e.g. 9900 = ₹99.00
    price_usd = Column(Integer, nullable=False) # e.g. 199 = $1.99
    original_price_inr = Column(Integer, nullable=True) # e.g. 19900
    
    # Digital Sensitivity Configuration JSON
    # { general: 98, red_dot: 95, scope_2x: 92, scope_4x: 88, sniper_scope: 58, free_look: 85, dpi: 440, fire_button: 46 }
    sensitivity_config = Column(JSON, nullable=False)
    
    version = Column(String(32), default="v1.0-OB46")
    is_published = Column(Boolean, default=True)
    rating = Column(String(8), default="4.9")
    review_count = Column(Integer, default=24)

    device_links = relationship("ProductDevice", back_populates="product", cascade="all, delete-orphan")

class ProductDevice(BaseModel):
    __tablename__ = "product_devices"

    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    device_id = Column(String(36), ForeignKey("devices.id"), nullable=False)
    compatibility = Column(String(32), default="verified") # verified, tested, compatible

    product = relationship("Product", back_populates="device_links")
    device = relationship("Device", back_populates="product_links")
