#!/usr/bin/env python3
"""
Verify database initialization and model registration.
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

# Set up test database path
TEST_DB = str(Path(__file__).parent.parent / "verify_models_test.db")
if os.path.exists(TEST_DB):
    os.unlink(TEST_DB)

# Set database URL
DATABASE_URL = f"sqlite:///{TEST_DB}"
os.environ["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL

print("=== Testing Database Initialization ===\n")

# Import the init_db function
from app.db.base_class import init_db

# Initialize the database
print("Initializing database...")
metadata = init_db(database_url=DATABASE_URL)

# Print final status
print("\n=== Test Completed ===")
print(f"Database file: {TEST_DB}")
print(f"Tables in metadata: {list(metadata.tables.keys())}")
