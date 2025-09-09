import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import Column, Integer, String, create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

# Create a simple base class for testing
Base = declarative_base()

# Define a simple test model
class TestTable(Base):
    __tablename__ = 'test_table'
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

# Test database path
test_db_path = str(Path(__file__).parent.parent / "test_simple.db")
TEST_DATABASE_URL = f"sqlite:///{test_db_path}"

def test_connection():
    # Remove existing test database if it exists
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    print(f"\n=== Creating test database at {test_db_path} ===")
    
    # Create engine and session
    engine = create_engine(TEST_DATABASE_URL, echo=True)
    SessionLocal = sessionmaker(bind=engine)
    
    # Create tables
    print("\n=== Creating tables ===")
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    print("\n=== Verifying tables ===")
    with SessionLocal() as session:
        # Check if tables exist
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        
        print("\nTables in database:")
        for table in tables:
            print(f"- {table}")
        
        if 'test_table' in tables:
            print("\n✅ Test table created successfully!")
            
            # Test insert
            test_item = TestTable(name="Test Item")
            session.add(test_item)
            session.commit()
            
            # Test query
            items = session.query(TestTable).all()
            print(f"\nItems in test_table: {len(items)}")
            for item in items:
                print(f"- {item.id}: {item.name}")
            
            return True
        else:
            print("\n❌ Test table was not created!")
            return False

if __name__ == "__main__":
    print("Testing database connection and table creation...")
    success = test_connection()
    
    if success:
        print("\n✅ Database test completed successfully!")
    else:
        print("\n❌ Database test failed!")
        sys.exit(1)
