from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database.connection import get_db
from backend.app.models.product import Product, ProductDevice
from backend.app.models.device import Device
from backend.app.schemas.product import ProductResponse

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=List[ProductResponse])
def get_products(
    tier: Optional[str] = None,
    device_id: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product).filter(Product.is_published == True)
    
    if tier:
        query = query.filter(Product.tier == tier.lower())
        
    if search:
        query = query.filter(Product.title.ilike(f"%{search}%") | Product.description.ilike(f"%{search}%"))

    if device_id:
        query = query.join(ProductDevice).filter(ProductDevice.device_id == device_id)

    products = query.order_by(Product.price_inr.desc()).all()
    
    # Enrich supported devices list
    results = []
    for p in products:
        supported = [link.device.model for link in p.device_links if link.device]
        p_dict = {
            "id": p.id,
            "title": p.title,
            "slug": p.slug,
            "description": p.description,
            "tier": p.tier,
            "price_inr": p.price_inr,
            "price_usd": p.price_usd,
            "original_price_inr": p.original_price_inr,
            "sensitivity_config": p.sensitivity_config,
            "version": p.version,
            "rating": p.rating,
            "review_count": p.review_count,
            "supported_devices": supported
        }
        results.append(p_dict)
    return results

@router.get("/{slug}", response_model=ProductResponse)
def get_product_by_slug(slug: str, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.slug == slug, Product.is_published == True).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
        
    supported = [link.device.model for link in p.device_links if link.device]
    return {
        "id": p.id,
        "title": p.title,
        "slug": p.slug,
        "description": p.description,
        "tier": p.tier,
        "price_inr": p.price_inr,
        "price_usd": p.price_usd,
        "original_price_inr": p.original_price_inr,
        "sensitivity_config": p.sensitivity_config,
        "version": p.version,
        "rating": p.rating,
        "review_count": p.review_count,
        "supported_devices": supported
    }
