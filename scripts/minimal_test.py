import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, Column, Integer, String, MetaData
from sqlalchemy.orm import declarative_base, sessionmaker

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Setup test database
TEST_DB = str(Path(__file__).parent.parent / "minimal_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Create a fresh metadata and base
metadata = MetaData()
Base = declarative_base(metadata=metadata)

# Define a minimal model
class TestUser(Base):
    __tablename__ = 'test_users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)

# Create engine and tables
print("Creating engine and tables...")
engine = create_engine(f"sqlite:///{TEST_DB}", echo=True)
Base.metadata.create_all(engine)

# Verify tables were created
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
    tables = [row[0] for row in result]
    print("\nTables in database:", tables)
    
    if 'test_users' in tables:
        print("✅ Test table created successfully!")
        
        # Test inserting data
        Session = sessionmaker(bind=engine)
        session = Session()
        
        try:
            user = TestUser(username="testuser")
            session.add(user)
            session.commit()
            print("✅ Successfully inserted test data!")
            
            # Verify data was inserted
            count = session.query(TestUser).count()
            print(f"✅ Found {count} test users in database")
            
        except Exception as e:
            print(f"❌ Error during database operations: {e}")
            session.rollback()
        finally:
            session.close()
    else:
        print("❌ Test table was not created!")
