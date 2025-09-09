import os
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, Column, Integer, String, MetaData, Table
from sqlalchemy.orm import declarative_base, sessionmaker

print("=== Testing Simple Database Creation ===\n")

# Create a fresh metadata and base class
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Define a simple model
class TestUser(Base):
    __tablename__ = 'test_users'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    email = Column(String(100), unique=True)

# Create a file-based SQLite database
test_db_path = str(Path(__file__).parent.parent / "test_simple.db")
if os.path.exists(test_db_path):
    os.remove(test_db_path)

database_url = f"sqlite:///{test_db_path}"
engine = create_engine(database_url, echo=True)

print("\n=== Creating tables ===")
Base.metadata.create_all(engine)

# Import text from SQLAlchemy
from sqlalchemy import text

# Verify tables were created
with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    # Insert a test record
    if 'test_users' in tables:
        print("\n=== Inserting test data ===")
        conn.execute(text("INSERT INTO test_users (name, email) VALUES ('Test User', 'test@example.com')"))
        conn.commit()
        
        # Query the test data
        result = conn.execute(text("SELECT * FROM test_users;"))
        print("\nTest users:")
        for row in result:
            # Convert row to a dictionary using column names as keys
            print({col: val for col, val in zip(result.keys(), row)})

print("\n=== Test completed ===")
