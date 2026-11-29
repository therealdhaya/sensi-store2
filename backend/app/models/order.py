from sqlalchemy import Column, String, Integer, ForeignKey, Text
from sqlalchemy.orm import relationship
import enum
from backend.app.models.base import BaseModel

class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"

class Order(BaseModel):
    __tablename__ = "orders"

    order_number = Column(String(64), unique=True, nullable=False, index=True)
    customer_email = Column(String(255), nullable=False, index=True)
    customer_name = Column(String(255), nullable=True)
    selected_device = Column(String(128), nullable=True)
    currency = Column(String(8), default="INR")
    total_amount = Column(Integer, nullable=False) # in minor units
    status = Column(String(32), default=OrderStatus.PENDING.value)
    
    payment_provider = Column(String(32), nullable=True) # razorpay, stripe
    payment_reference = Column(String(128), nullable=True)

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    entitlements = relationship("Entitlement", back_populates="order", cascade="all, delete-orphan")

class OrderItem(BaseModel):
    __tablename__ = "order_items"

    order_id = Column(String(36), ForeignKey("orders.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    product_title = Column(String(255), nullable=False)
    price = Column(Integer, nullable=False)
    quantity = Column(Integer, default=1)

    order = relationship("Order", back_populates="items")

class Entitlement(BaseModel):
    __tablename__ = "entitlements"

    order_id = Column(String(36), ForeignKey("orders.id"), nullable=False)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    customer_email = Column(String(255), nullable=False, index=True)
    download_token = Column(String(128), unique=True, nullable=False)
    downloads_count = Column(Integer, default=0)
    max_downloads = Column(Integer, default=10)
    is_active = Column(String(16), default="active")

    order = relationship("Order", back_populates="entitlements")
