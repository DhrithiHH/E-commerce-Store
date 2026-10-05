from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.routers.auth import verify_token
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    Order as OrderModel, OrderItem as OrderItemModel,
    CartItem as CartItemModel, Product as ProductModel,
    Payment as PaymentModel
)
from app.config import settings
import uuid

router = APIRouter()

# ─── Pydantic schemas ────────────────────────────────────────────────────────

class OrderItemSchema(BaseModel):
    product_id: str
    name: str
    price: float
    quantity: int
    subtotal: float
    image_url: Optional[str] = None

class ShippingAddress(BaseModel):
    first_name: str
    last_name: str
    address: str
    city: str
    state: str
    zip_code: str
    country: str = "India"
    phone: str

class OrderSchema(BaseModel):
    id: str
    user_id: str
    items: List[OrderItemSchema]
    shipping_address: Optional[ShippingAddress] = None
    subtotal: float
    tax: float
    shipping: float
    total: float
    status: str
    payment_method: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class CreateOrderRequest(BaseModel):
    shipping_address: ShippingAddress
    payment_method: str = "razorpay"

class OrderList(BaseModel):
    orders: List[OrderSchema]
    total: int

class RazorpayOrderResponse(BaseModel):
    order_id: str
    razorpay_order_id: str
    razorpay_key_id: str
    amount: int          # amount in paise
    currency: str

class PaymentVerificationRequest(BaseModel):
    order_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

# ─── Helpers ─────────────────────────────────────────────────────────────────

def _order_to_schema(db_order: OrderModel, db: Session) -> OrderSchema:
    """Convert a database Order to the Pydantic response schema"""
    order_items = db.query(OrderItemModel).filter(OrderItemModel.order_id == db_order.id).all()
    items = [
        OrderItemSchema(
            product_id=item.product_id,
            name=item.name,
            price=item.price,
            quantity=item.quantity,
            subtotal=item.subtotal,
            image_url=item.image_url
        ) for item in order_items
    ]

    shipping_address = None
    if db_order.shipping_address and isinstance(db_order.shipping_address, dict):
        try:
            shipping_address = ShippingAddress(**db_order.shipping_address)
        except Exception:
            shipping_address = None

    return OrderSchema(
        id=db_order.id,
        user_id=db_order.user_id,
        items=items,
        shipping_address=shipping_address,
        subtotal=db_order.subtotal,
        tax=db_order.tax,
        shipping=db_order.shipping,
        total=db_order.total,
        status=db_order.status,
        payment_method=db_order.payment_method,
        created_at=db_order.created_at,
        updated_at=db_order.updated_at
    )

# ─── Order endpoints ──────────────────────────────────────────────────────────

@router.post("/", response_model=OrderSchema)
async def create_order(
    request: CreateOrderRequest,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Create a new order from the user's cart (persisted in PostgreSQL)"""
    cart_items = db.query(CartItemModel).filter(CartItemModel.user_id == current_user_id).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order_items_data = []
    for cart_item in cart_items:
        product = db.query(ProductModel).filter(ProductModel.id == cart_item.product_id).first()
        if not product:
            continue
        subtotal = product.price * cart_item.quantity
        order_items_data.append({
            "product_id": product.id,
            "name": product.name,
            "price": product.price,
            "quantity": cart_item.quantity,
            "subtotal": subtotal,
            "image_url": product.image_url
        })

    if not order_items_data:
        raise HTTPException(status_code=400, detail="No valid products in cart")

    subtotal = sum(item["subtotal"] for item in order_items_data)
    tax = round(subtotal * 0.18, 2)          # 18% GST
    shipping_cost = 0.0 if subtotal >= 500 else 49.0   # Free shipping over ₹500
    total = round(subtotal + tax + shipping_cost, 2)

    order_id = f"order_{uuid.uuid4().hex[:8]}"
    now = datetime.utcnow()

    db_order = OrderModel(
        id=order_id,
        user_id=current_user_id,
        status="pending",
        subtotal=subtotal,
        tax=tax,
        shipping=shipping_cost,
        total=total,
        shipping_address=request.shipping_address.dict(),
        payment_method=request.payment_method,
        created_at=now,
        updated_at=now
    )
    db.add(db_order)

    for item_data in order_items_data:
        db.add(OrderItemModel(order_id=order_id, **item_data))

    # Clear cart server-side
    db.query(CartItemModel).filter(CartItemModel.user_id == current_user_id).delete()
    db.commit()
    db.refresh(db_order)

    return _order_to_schema(db_order, db)


@router.get("/", response_model=OrderList)
def get_user_orders(
    current_user_id: str = Depends(verify_token),
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get user's order history"""
    query = db.query(OrderModel).filter(OrderModel.user_id == current_user_id)
    total = query.count()
    db_orders = query.order_by(OrderModel.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return OrderList(orders=[_order_to_schema(o, db) for o in db_orders], total=total)


# NOTE: /payment-config MUST be declared before /{order_id} so FastAPI doesn't
# capture the literal string "payment-config" as an order_id path parameter.
@router.get("/payment-config")
async def get_payment_config():
    """
    Return Razorpay configuration status.
    No authentication required — called by the checkout page on load.
    """
    configured = bool(settings.razorpay_key_id and settings.razorpay_key_secret)
    return {
        "razorpay_configured": configured,
        # Only expose the key_id (public); NEVER expose the secret
        "razorpay_key_id": settings.razorpay_key_id if configured else None,
        "currency": "INR"
    }


@router.get("/{order_id}", response_model=OrderSchema)
async def get_order(
    order_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """Get a specific order (owner only)"""
    db_order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    if db_order.user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return _order_to_schema(db_order, db)


# ─── Razorpay payment endpoints ───────────────────────────────────────────────

@router.post("/{order_id}/razorpay", response_model=RazorpayOrderResponse)
async def create_razorpay_order(
    order_id: str,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Create a Razorpay payment order for a pending application order.
    Returns 503 (not 500) when Razorpay credentials are not configured,
    so the frontend can show a user-friendly message instead of crashing.
    """
    if not settings.razorpay_key_id or not settings.razorpay_key_secret:
        raise HTTPException(
            status_code=503,
            detail="Online payment is currently unavailable. Razorpay is not configured."
        )

    db_order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    if db_order.user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if db_order.status != "pending":
        raise HTTPException(status_code=400, detail="Order is not in pending status")

    # Check if a payment record already exists (idempotency)
    existing_payment = db.query(PaymentModel).filter(PaymentModel.order_id == order_id).first()
    if existing_payment and existing_payment.status == "created":
        return RazorpayOrderResponse(
            order_id=order_id,
            razorpay_order_id=existing_payment.razorpay_order_id,
            razorpay_key_id=settings.razorpay_key_id,
            amount=int(db_order.total * 100),
            currency="INR"
        )

    try:
        import razorpay
        client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))

        amount_paise = int(db_order.total * 100)
        razorpay_order = client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "receipt": order_id,
        })

        payment = PaymentModel(
            order_id=order_id,
            razorpay_order_id=razorpay_order["id"],
            amount=db_order.total,
            currency="INR",
            status="created"
        )
        db.add(payment)
        db.commit()

        print(f"[OK] Razorpay order created: {razorpay_order['id']} for {order_id}", flush=True)

        return RazorpayOrderResponse(
            order_id=order_id,
            razorpay_order_id=razorpay_order["id"],
            razorpay_key_id=settings.razorpay_key_id,
            amount=amount_paise,
            currency="INR"
        )
    except Exception as e:
        print(f"[ERROR] Razorpay order creation failed: {e}", flush=True)
        raise HTTPException(status_code=500, detail=f"Payment initiation failed: {str(e)}")


@router.post("/verify-payment")
async def verify_razorpay_payment(
    request: PaymentVerificationRequest,
    current_user_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Verify Razorpay payment signature on the backend.
    Payment status is NEVER trusted from the frontend alone.
    """
    if not settings.razorpay_key_id or not settings.razorpay_key_secret:
        raise HTTPException(
            status_code=503,
            detail="Online payment is currently unavailable. Razorpay is not configured."
        )

    db_order = db.query(OrderModel).filter(OrderModel.id == request.order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    if db_order.user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    try:
        import razorpay
        client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))

        client.utility.verify_payment_signature({
            "razorpay_order_id": request.razorpay_order_id,
            "razorpay_payment_id": request.razorpay_payment_id,
            "razorpay_signature": request.razorpay_signature
        })
    except Exception as e:
        # Signature mismatch or other verification error
        payment = db.query(PaymentModel).filter(PaymentModel.order_id == request.order_id).first()
        if payment:
            payment.status = "failed"
            payment.updated_at = datetime.utcnow()
            db.commit()
        print(f"[ERROR] Payment verification failed for {request.order_id}: {e}", flush=True)
        raise HTTPException(status_code=400, detail="Payment signature verification failed")

    # Signature verified — update payment + order records
    payment = db.query(PaymentModel).filter(PaymentModel.order_id == request.order_id).first()
    if payment:
        payment.razorpay_payment_id = request.razorpay_payment_id
        payment.razorpay_signature = request.razorpay_signature
        payment.status = "paid"
        payment.updated_at = datetime.utcnow()

    db_order.status = "confirmed"
    db_order.updated_at = datetime.utcnow()
    db.commit()

    print(f"[OK] Payment verified and order confirmed: {request.order_id}", flush=True)

    return {
        "message": "Payment verified successfully",
        "order_id": request.order_id,
        "payment_id": request.razorpay_payment_id,
        "status": "confirmed"
    }
