import os
import sys

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, init_db
from app.models import Base
from sqlalchemy import text, inspect

def fix_and_initialize_db():
    print("=" * 60, flush=True)
    print("🔧 Aiven PostgreSQL Schema Verification & Migration", flush=True)
    print("=" * 60, flush=True)
    
    if engine is None:
        print("[ERROR] Database engine is not configured in .env", flush=True)
        return
    
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT current_database(), current_user;"))
            db, user = result.fetchone()
            print(f"[OK] Connected to database: '{db}' as user: '{user}'", flush=True)
            
            # Inspect existing tables
            inspector = inspect(engine)
            existing_tables = inspector.get_table_names()
            print(f"[INFO] Existing tables in database: {existing_tables}", flush=True)
            
            # Check if an incompatible 'users' table exists (e.g. id is UUID instead of VARCHAR)
            if "users" in existing_tables:
                columns = {col["name"]: str(col["type"]).lower() for col in inspector.get_columns("users")}
                user_id_type = columns.get("id", "")
                print(f"[INFO] Found existing 'users' table. 'id' column type: {user_id_type}", flush=True)
                
                if "uuid" in user_id_type:
                    print("[WARN] Incompatible 'users' table detected (UUID id from an older/external project)!", flush=True)
                    print("[ACTION] Dropping old incompatible tables to allow fresh e-commerce schema...", flush=True)
                    
                    # Drop tables that might conflict
                    for tbl in ["payments", "order_items", "orders", "cart_items", "favorites", "products", "users"]:
                        conn.execute(text(f"DROP TABLE IF EXISTS {tbl} CASCADE;"))
                    conn.commit()
                    print("[OK] Conflicting legacy tables dropped successfully.", flush=True)
            
            # Create all tables using current SQLAlchemy models
            print("[ACTION] Creating all e-commerce tables...", flush=True)
            Base.metadata.create_all(bind=engine)
            print("[OK] All tables (users, products, orders, cart_items, favorites, payments) created successfully!", flush=True)
        
        # Seed initial sample data and accounts
        print("[ACTION] Seeding sample products and test accounts...", flush=True)
        init_db()
        print("[SUCCESS] Database initialized successfully!", flush=True)
        print("  - Admin User: admin@ecommerce.com (Password: admin123)")
        print("  - Test User:  test@example.com  (Password: password)")
        print("=" * 60, flush=True)
        
    except Exception as e:
        print(f"[ERROR] Failed during database setup: {e}", flush=True)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_and_initialize_db()
