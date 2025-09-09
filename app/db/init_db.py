import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext

from app import crud, models, schemas
from app.core.config import settings
from app.db.base_class import Base
from app.db.session import async_engine, async_session

# Initialize password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Make sure all SQL Alchemy models are imported before initializing DB
# Otherwise, SQL Alchemy might fail to initialize relationships properly
from app.models import *  # noqa: F401, E402


async def init_db() -> None:
    """Initialize the database with initial data."""
    async with async_engine.begin() as conn:
        # Create all database tables
        logger.info("Creating database tables...")
        await conn.run_sync(Base.metadata.create_all)
    
    # Create default admin user if it doesn't exist
    await create_initial_admin()


async def create_initial_admin() -> None:
    """Create the initial admin user if it doesn't exist."""
    logger.info("Checking for admin user...")
    
    # Check if admin user already exists
    admin_email = settings.FIRST_SUPERUSER
    admin_password = settings.FIRST_SUPERUSER_PASSWORD
    
    if not admin_email or not admin_password:
        logger.warning(
            "FIRST_SUPERUSER or FIRST_SUPERUSER_PASSWORD not set. "
            "Skipping admin user creation."
        )
        return
    
    async with async_session() as db:
        user = await crud.user.get_by_email(db, email=admin_email)
        if not user:
            logger.info("Creating initial admin user...")
            
            user_in = schemas.UserCreate(
                email=admin_email,
                password=admin_password,
                full_name="Admin User",
                is_superuser=True,
            )
            
            user = await crud.user.create(db, obj_in=user_in)
            await db.commit()
            logger.info(f"Admin user created with email: {admin_email}")
        else:
            logger.info("Admin user already exists.")


async def init() -> None:
    """Initialize the database asynchronously.
    
    This function is designed to be called during application startup.
    """
    logger.info("Initializing database...")
    try:
        await init_db()
        logger.info("Database initialization completed successfully.")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise


if __name__ == "__main__":
    # This block is for direct script execution (e.g., python -m app.db.init_db)
    import asyncio
    
    logger.info("Running database initialization script...")
    asyncio.run(init())
    logger.info("Database initialization script completed.")
