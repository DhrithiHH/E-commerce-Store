import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine
from sqlalchemy import text, inspect

def check_db():
    print("Inspecting Aiven PostgreSQL tables...", flush=True)
    with engine.connect() as conn:
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        print(f"Existing tables in database: {tables}", flush=True)
        
        for table in tables:
            print(f"\nColumns in table '{table}':", flush=True)
            for col in inspector.get_columns(table):
                print(f"  - {col['name']}: {col['type']}", flush=True)

if __name__ == "__main__":
    check_db()
