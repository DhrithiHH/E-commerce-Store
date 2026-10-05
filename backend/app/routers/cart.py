from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from app.routers.auth import verify_token
from app.database import get_db
from app.models import CartItem as CartItemModel, Product
from sqlalchemy.orm import Session

router = APIRouter()

# Pydantic models
class CartItemResponse(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int
    subtotal: float
    image_url: Optional[str] = None

class CartResponse(BaseModel):
    items: List[CartItemResponse]
    total_items: int
    subtotal: float
    tax: float
    shipping: float
    total: float

class AddToCartRequest(BaseModel):
    product_id: str
    quantity: int = 1

class UpdateCartItemRequest(BaseModel):
    quantity: int

def _build_cart_response(db: Session, user_id: str) -> CartResponse:
    """Build cart response from database cart items"""
    cart_items = db.query(CartItemModel).filter(CartItemModel.user_id == user_id).all()
    
    items = []
    for cart_item in cart_items:
        product = db.query(Product).filter(Product.id == cart_item.product_id).first()
        if product:
            subtotal = product.price * cart_item.quantity
            items.append(CartItemResponse(
                product_id=product.id,
                name=product.name,
                price=product.price,
                quantity=cart_item.quantity,
                subtotal=subtotal,
                image_url=product.image_url
            ))
    
    subtotal = sum(item.subtotal for item in items)
    total_items = sum(item.quantity for item in items)
    tax = round(subtotal * 0.08, 2)
    shipping = 0 if subtotal >= 50 else 5.99
    total = round(subtotal + tax + shipping, 2)
    
    return CartResponse(
        items=items,
        total_items=total_items,
        subtotal=subtotal,
        tax=tax,
        shipping=shipping,
        total=total
    )

@router.get("/", response_model=CartResponse)
async def get_cart(current_user_id: str = Depends(verify_token), db: Session = Depends(get_db)):
    """Get user's shopping cart from database"""
    return _build_cart_response(db, current_user_id)

@router.post("/add", response_model=CartResponse)
async def add_to_cart(
    request: AddToCartRequest,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Add item to cart (persisted in PostgreSQL)"""
    # Verify product exists
    product = db.query(Product).filter(Product.id == request.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if item already in cart
    existing = db.query(CartItemModel).filter(
        CartItemModel.user_id == current_user_id,
        CartItemModel.product_id == request.product_id
    ).first()
    
    if existing:
        existing.quantity += request.quantity
    else:
        new_item = CartItemModel(
            user_id=current_user_id,
            product_id=request.product_id,
            quantity=request.quantity
        )
        db.add(new_item)
    
    db.commit()
    return _build_cart_response(db, current_user_id)

@router.delete("/items/{product_id}")
async def remove_cart_item(
    product_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Remove item from cart"""
    item = db.query(CartItemModel).filter(
        CartItemModel.user_id == current_user_id,
        CartItemModel.product_id == product_id
    ).first()
    
    if item:
        db.delete(item)
        db.commit()
    
    return {"message": "Item removed"}

@router.put("/items/{product_id}", response_model=CartResponse)
async def update_cart_item(
    product_id: str,
    request: UpdateCartItemRequest,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Update cart item quantity"""
    item = db.query(CartItemModel).filter(
        CartItemModel.user_id == current_user_id,
        CartItemModel.product_id == product_id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in cart")
    
    if request.quantity <= 0:
        db.delete(item)
    else:
        item.quantity = request.quantity
    
    db.commit()
    return _build_cart_response(db, current_user_id)

@router.delete("/")
async def clear_cart(current_user_id: str = Depends(verify_token), db: Session = Depends(get_db)):
    """Clear user's shopping cart"""
    db.query(CartItemModel).filter(CartItemModel.user_id == current_user_id).delete()
    db.commit()
    return {"message": "Cart cleared"}
