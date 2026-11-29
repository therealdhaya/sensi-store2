from sqlalchemy import Column, String, Integer, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from backend.app.models.base import BaseModel

class DeviceOS(str, enum.Enum):
    ANDROID = "android"
    IOS = "ios"

class Device(BaseModel):
    __tablename__ = "devices"

    brand = Column(String(64), nullable=False, index=True)   # Apple, Samsung, OnePlus, etc.
    model = Column(String(128), nullable=False, index=True)  # iPhone 15 Pro, Galaxy S24 Ultra
    os = Column(String(16), nullable=False)                  # android or ios
    screen_hz = Column(Integer, default=60)                  # 60, 90, 120, 144
    generation = Column(String(32), nullable=True)           # e.g., 2024, Flagship

    product_links = relationship("ProductDevice", back_populates="device", cascade="all, delete-orphan")
