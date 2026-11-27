from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base
import os
from dotenv import load_dotenv

# Load .env file so DATABASE_URL is available at import time
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

# Database URL — defaults to localhost PostgreSQL with psycopg2 driver
_raw_url = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/ecommerce")

# Ensure psycopg2 driver is used (SQLAlchemy 2.x defaults to psycopg3 otherwise)
if _raw_url.startswith("postgresql://") or _raw_url.startswith("postgres://"):
    DATABASE_URL = _raw_url.replace("postgresql://", "postgresql+psycopg2://", 1).replace("postgres://", "postgresql+psycopg2://", 1)
else:
    DATABASE_URL = _raw_url

# Create engine with connection pool settings for local development
try:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
        echo=False,
        pool_size=5,
        max_overflow=10
    )
    print("[OK] Database engine created for: " + (DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else DATABASE_URL), flush=True)
except Exception as e:
    print("[WARN] Could not create database engine: " + str(e), flush=True)
    engine = None

# Create session factory
if engine:
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
else:
    SessionLocal = None

def get_db():
    """Dependency to get database session"""
    if engine is None or SessionLocal is None:
        raise Exception("Database not configured. Please set DATABASE_URL environment variable.")
    
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def create_tables() -> bool:
    """Create all tables using SQLAlchemy models"""
    if engine is None:
        print("[WARN] Database engine not available, skipping table creation", flush=True)
        return False
    try:
        Base.metadata.create_all(bind=engine)
        print("[OK] Database tables created/verified successfully", flush=True)
        return True
    except Exception as e:
        print("[WARN] Could not create tables: " + str(e), flush=True)
        return False

def init_db():
    """Initialize database with tables and sample data"""
    if engine is None or SessionLocal is None:
        print("[WARN] Database not configured, skipping initialization", flush=True)
        return
    
    # Create tables
    if not create_tables():
        print("[WARN] Skipping seeding because table creation failed", flush=True)
        return
    
    try:
        from passlib.context import CryptContext
        from app.models import Product, User
        
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        db = SessionLocal()
        
        try:
            # Seed sample products if empty
            if db.query(Product).count() == 0:
                sample_products = [
                    Product(id="1", name="Wireless Bluetooth Headphones", description="High-quality wireless headphones with noise cancellation", price=99.99, category="Electronics", image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400", stock=50, rating=4.5),
                    Product(id="2", name="Smart Fitness Watch", description="Track your fitness goals with this advanced smartwatch", price=199.99, category="Electronics", image_url="https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400", stock=25, rating=4.3),
                    Product(id="3", name="Organic Cotton T-Shirt", description="Comfortable and eco-friendly cotton t-shirt", price=29.99, category="Clothing", image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400", stock=100, rating=4.7),
                    Product(id="4", name="Stainless Steel Water Bottle", description="Keep your drinks cold for hours with this insulated bottle", price=24.99, category="Home & Garden", image_url="https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=400", stock=75, rating=4.6),
                    Product(id="5", name="Professional Camera Lens", description="High-quality camera lens for professional photography", price=599.99, category="Electronics", image_url="https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400", stock=15, rating=4.8),
                    Product(id="6", name="Leather Handbag", description="Elegant leather handbag perfect for everyday use", price=89.99, category="Clothing", image_url="https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400", stock=30, rating=4.4),
                    Product(id="7", name="Canvas Backpack", description="Durable canvas backpack for travel and daily adventures", price=45.99, category="Clothing", image_url="https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400", stock=40, rating=4.6),
                    Product(id="8", name="Running Shoes", description="Comfortable running shoes with excellent cushioning", price=129.99, category="Sports", image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400", stock=40, rating=4.3),
                ]
                for product in sample_products:
                    db.add(product)
                print("[OK] Sample products seeded", flush=True)
            
            # Seed sample users if empty
            if db.query(User).count() == 0:
                admin_user = User(
                    id="admin_1",
                    email="admin@ecommerce.com",
                    name="Admin User",
                    password_hash=pwd_context.hash("admin123"),
                    role="admin"
                )
                test_user = User(
                    id="user_1",
                    email="test@example.com",
                    name="Test User",
                    password_hash=pwd_context.hash("password"),
                    role="customer"
                )
                db.add(admin_user)
                db.add(test_user)
                print("[OK] Sample users seeded (admin@ecommerce.com / admin123, test@example.com / password)", flush=True)
            
            db.commit()
            print("[OK] Database initialization complete", flush=True)
            
        except Exception as e:
            print("[ERROR] Error initializing database: " + str(e), flush=True)
            import traceback
            traceback.print_exc()
            db.rollback()
        finally:
            db.close()
    except Exception as e:
        print("[WARN] Database initialization failed: " + str(e), flush=True)
        import traceback
        traceback.print_exc()
