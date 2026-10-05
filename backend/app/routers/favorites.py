from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.routers.auth import verify_token
from app.database import get_db
from app.models import Favorite, Product

router = APIRouter()

# Pydantic models
class FavoriteProductResponse(BaseModel):
    id: str
    name: str
    description: str
    price: float
    currency: str = "USD"
    category: str
    image_url: str
    stock: int
    rating: Optional[float] = None
    review_count: Optional[int] = None

@router.get("/", response_model=List[FavoriteProductResponse])
async def get_favorites(
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Get user's favorite products"""
    favorites = db.query(Favorite).filter(Favorite.user_id == current_user_id).all()
    
    if not favorites:
        return []
    
    product_ids = [fav.product_id for fav in favorites]
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    
    return [
        FavoriteProductResponse(
            id=product.id,
            name=product.name,
            description=product.description or "",
            price=product.price,
            currency="USD",
            category=product.category or "",
            image_url=product.image_url or "",
            stock=product.stock or 0,
            rating=product.rating,
            review_count=0
        ) for product in products
    ]

@router.post("/{product_id}")
async def add_favorite(
    product_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Add a product to favorites"""
    # Check if product exists
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if already favorited
    existing = db.query(Favorite).filter(
        and_(Favorite.user_id == current_user_id, Favorite.product_id == product_id)
    ).first()
    
    if existing:
        return {"message": "Product already in favorites", "product_id": product_id}
    
    favorite = Favorite(user_id=current_user_id, product_id=product_id)
    db.add(favorite)
    db.commit()
    
    return {"message": "Product added to favorites", "product_id": product_id}

@router.delete("/{product_id}")
async def remove_favorite(
    product_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Remove a product from favorites"""
    favorite = db.query(Favorite).filter(
        and_(Favorite.user_id == current_user_id, Favorite.product_id == product_id)
    ).first()
    
    if not favorite:
        raise HTTPException(status_code=404, detail="Favorite not found")
    
    db.delete(favorite)
    db.commit()
    
    return {"message": "Product removed from favorites", "product_id": product_id}

@router.get("/check/{product_id}")
async def check_favorite(
    product_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Check if a product is favorited by the user"""
    favorite = db.query(Favorite).filter(
        and_(Favorite.user_id == current_user_id, Favorite.product_id == product_id)
    ).first()
    
    return {"is_favorited": favorite is not None}
