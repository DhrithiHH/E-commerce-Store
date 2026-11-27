from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn
import os

from app.config import settings
from app.database import init_db

# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup — initialize database tables and seed data
    print("[START] Starting E-commerce Store Backend...", flush=True)
    init_db()
    print("[OK] Application startup complete!", flush=True)
    yield
    # Shutdown
    print("[STOP] Shutting down E-commerce Store Backend...", flush=True)

# Create FastAPI app
app = FastAPI(
    title="E-commerce Store API",
    description="Full-stack e-commerce store backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware — supports any local port and deployed frontend domains
cors_origins = settings.allowed_origins
if "*" in cors_origins or not cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=r"^https?://.*",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    print("[OK] CORS configured: all origins and ports allowed", flush=True)
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_origin_regex=r"^https?://.*",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    print("[OK] CORS configured for: " + str(cors_origins), flush=True)

# Import and register routers
from app.routers import auth, products, cart, orders, admin, upload, favorites

router_configs = [
    (auth.router, "/api/v1/auth", "Authentication"),
    (products.router, "/api/v1/products", "Products"),
    (cart.router, "/api/v1/cart", "Cart"),
    (orders.router, "/api/v1/orders", "Orders"),
    (admin.router, "/api/v1/admin", "Admin"),
    (upload.router, "/api/v1/upload", "Upload"),
    (favorites.router, "/api/v1/favorites", "Favorites"),
]

for router, prefix, tag in router_configs:
    app.include_router(router, prefix=prefix, tags=[tag])
    print("[OK] Router registered: " + prefix, flush=True)

# Mount static files for local uploads fallback
if os.path.exists("uploads"):
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ecommerce-store-backend",
        "version": "1.0.0"
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to E-commerce Store API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", settings.port))
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=port,
        reload=settings.debug
    )
