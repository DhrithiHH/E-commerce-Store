from fastapi import APIRouter, HTTPException, Query, Depends, Request
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product as ProductModel

router = APIRouter()

# Pydantic models
class Product(BaseModel):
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

class ProductList(BaseModel):
    products: List[Product]
    total: int
    page: int
    limit: int
    has_next: bool
    has_prev: bool

class Category(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None

# Fallback categories (used only if database has no products yet)
mock_categories = [
    {"id": "1", "name": "Electronics", "description": "Electronic devices and accessories"},
    {"id": "2", "name": "Clothing", "description": "Fashion and apparel"},
    {"id": "3", "name": "Home & Garden", "description": "Home improvement and gardening"},
    {"id": "4", "name": "Sports", "description": "Sports equipment and activewear"},
    {"id": "5", "name": "Books", "description": "Books and educational materials"}
]

@router.get("/", response_model=ProductList)
async def get_products(
    request: Request,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search query"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    sort_by: Optional[str] = Query("name", description="Sort by field"),
    sort_order: Optional[str] = Query("asc", description="Sort order (asc/desc)"),
    db: Session = Depends(get_db)
):
    """Get products with filtering, searching, and pagination"""
    query = db.query(ProductModel)
    
    # Apply category filter
    if category:
        query = query.filter(ProductModel.category.ilike(f"%{category}%"))
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            ProductModel.name.ilike(search_term) | 
            ProductModel.description.ilike(search_term)
        )
    
    # Apply price filters
    if min_price is not None:
        query = query.filter(ProductModel.price >= min_price)
    if max_price is not None:
        query = query.filter(ProductModel.price <= max_price)
    
    # Apply sorting
    sort_column = {
        "name": ProductModel.name,
        "price": ProductModel.price,
        "rating": ProductModel.rating,
    }.get(sort_by, ProductModel.name)
    
    query = query.order_by(sort_column.asc() if sort_order == "asc" else sort_column.desc())
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    db_products = query.offset(offset).limit(limit).all()
    
    products = [
        Product(
            id=p.id,
            name=p.name,
            description=p.description,
            price=p.price,
            currency="USD",
            category=p.category,
            image_url=p.image_url or "",
            stock=p.stock,
            rating=p.rating,
            review_count=0
        ) for p in db_products
    ]
    
    return ProductList(
        products=products,
        total=total,
        page=page,
        limit=limit,
        has_next=offset + limit < total,
        has_prev=page > 1
    )

@router.get("/categories", response_model=List[Category])
async def get_categories(db: Session = Depends(get_db)):
    """Get all product categories from database"""
    categories = db.query(ProductModel.category).distinct().all()
    
    category_list = []
    for idx, (category_name,) in enumerate(categories, start=1):
        if category_name:
            category_list.append(Category(
                id=str(idx),
                name=category_name,
                description=f"Products in {category_name} category"
            ))
    
    # Fallback to mock categories if none in database
    if not category_list:
        category_list = [Category(**c) for c in mock_categories]
    
    return category_list

@router.get("/featured", response_model=List[Product])
async def get_featured_products(request: Request, db: Session = Depends(get_db)):
    """Get featured products (top rated)"""
    db_products = db.query(ProductModel).order_by(ProductModel.rating.desc()).limit(3).all()
    
    return [
        Product(
            id=p.id,
            name=p.name,
            description=p.description,
            price=p.price,
            currency="USD",
            category=p.category,
            image_url=p.image_url or "",
            stock=p.stock,
            rating=p.rating,
            review_count=0
        ) for p in db_products
    ]

@router.get("/search/suggestions")
async def get_search_suggestions(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """Get search suggestions from database"""
    if len(q) < 2:
        return {"suggestions": []}
    
    search_term = f"%{q}%"
    products = db.query(ProductModel.name).filter(
        ProductModel.name.ilike(search_term)
    ).limit(5).all()
    
    suggestions = [p.name for p in products]
    
    # Also suggest matching categories
    categories = db.query(ProductModel.category).filter(
        ProductModel.category.ilike(search_term)
    ).distinct().limit(3).all()
    suggestions.extend([c[0] for c in categories])
    
    return {"suggestions": list(set(suggestions))[:5]}

@router.get("/{product_id}", response_model=Product)
async def get_product(product_id: str, request: Request, db: Session = Depends(get_db)):
    """Get product by ID"""
    db_product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
    
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return Product(
        id=db_product.id,
        name=db_product.name,
        description=db_product.description,
        price=db_product.price,
        currency="USD",
        category=db_product.category,
        image_url=db_product.image_url or "",
        stock=db_product.stock,
        rating=db_product.rating,
        review_count=0
    )
