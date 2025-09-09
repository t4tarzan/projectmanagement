import sys
from pathlib import Path
import os

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

# Set up test database
TEST_DB = str(Path(__file__).parent.parent / "minimal_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set environment variable for test database
os.environ["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{TEST_DB}"

# Now import SQLAlchemy and create models
from sqlalchemy import Column, Integer, String, create_engine, text, MetaData
from sqlalchemy.orm import declarative_base, sessionmaker

print("=== Testing Minimal SQLAlchemy Setup ===\n")

# Create a fresh metadata and base class
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Define a minimal model
class TestModel(Base):
    __tablename__ = "test_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    value = Column(Integer)

# Create engine and tables
engine = create_engine(os.environ["SQLALCHEMY_DATABASE_URI"])
print("Creating tables...")
Base.metadata.create_all(engine)

# Verify table was created
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    if 'test_models' in tables:
        print("\n✅ Test model table was created successfully!")
        
        # Test inserting and querying data
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        # Add a test record
        test_record = TestModel(name="test", value=42)
        db.add(test_record)
        db.commit()
        
        # Query the record
        result = db.query(TestModel).filter(TestModel.name == "test").first()
        if result and result.value == 42:
            print("✅ Successfully inserted and queried test record!")
        else:
            print("❌ Failed to query test record!")
    else:
        print("\n❌ Test model table was not created!")
