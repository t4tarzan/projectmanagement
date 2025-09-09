import sys
from pathlib import Path
import asyncio

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the application's Base and models
from app.db.base_class import Base

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test_app.db")
if Path(test_db_path).exists():
    Path(test_db_path).unlink()

test_db_url = f"sqlite:///{test_db_path}"

def test_database_initialization():
    print("=== Testing Database Initialization ===\n")
    
    # Create engine
    engine = create_engine(test_db_url, echo=True)
    
    # Create tables
    print("Creating tables...")
    Base.metadata.create_all(engine)
    
    # Verify tables were created
    print("\n=== Verifying Tables ===")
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
            return False
        
        print("\n✅ All expected tables were created!")
        
        # Check table structures
        print("\n=== Table Structures ===")
        for table_name in tables:
            print(f"\nTable: {table_name}")
            result = conn.execute(text(f"PRAGMA table_info({table_name});"))
            for row in result:
                print(f"  Column: {row[1]} ({row[2]})")
    
    return True

if __name__ == "__main__":
    print("Starting database initialization test...")
    success = test_database_initialization()
    
    if success:
        print("\n✅ Database initialization test completed successfully!")
    else:
        print("\n❌ Database initialization test failed!")
        sys.exit(1)
