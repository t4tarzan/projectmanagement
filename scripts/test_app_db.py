import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the application's database initialization
from app.db.init_db import init_db

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test_app.db")
if os.path.exists(test_db_path):
    os.remove(test_db_path)

# Set up the test database URL
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{test_db_path}"

print("=== Testing Application Database Initialization ===\n")

# Initialize the database
print("Initializing database...")
import asyncio
asyncio.run(init_db())

# Create an engine to the test database
engine = create_engine(f"sqlite:///{test_db_path}", echo=True)

# Verify tables were created
print("\n=== Verifying tables ===")
with engine.connect() as conn:
    # Get all tables
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    # Check for expected tables
    expected_tables = {'users', 'projects', 'project_members', 'tasks', 'labels', 'task_labels', 'comments'}
    missing_tables = expected_tables - set(tables)
    
    if missing_tables:
        print(f"\n❌ Missing tables: {missing_tables}")
    else:
        print("\n✅ All expected tables were created!")
    
    # Check table structures
    print("\n=== Table Structures ===")
    for table_name in tables:
        print(f"\nTable: {table_name}")
        try:
            result = conn.execute(text(f"PRAGMA table_info({table_name});"))
            for row in result:
                print(f"  Column: {row[1]} ({row[2]})")
        except Exception as e:
            print(f"  Error: {e}")

print("\n=== Test completed ===")
