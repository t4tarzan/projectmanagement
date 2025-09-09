from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from app.core.config import settings

# Create SQLAlchemy engines
engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    pool_pre_ping=True,  # Enable connection health checks
    pool_size=settings.POOL_SIZE,  # Connection pool size
    max_overflow=settings.MAX_OVERFLOW,  # Max overflow connections
    pool_recycle=settings.POOL_RECYCLE,  # Recycle connections after this many seconds
    pool_timeout=settings.POOL_TIMEOUT,  # Timeout for getting a connection from the pool
)

# Create async engine (for SQLite, use aiosqlite)
async_db_url = settings.SQLALCHEMY_DATABASE_URI
if async_db_url.startswith('sqlite://'):
    # Convert to aiosqlite URL format
    async_db_url = 'sqlite+aiosqlite:///' + async_db_url.split('///')[-1]

async_engine = create_async_engine(
    async_db_url,
    echo=True,
    future=True
)

# Create session factories
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
async_session = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for all models
Base = declarative_base()

# Dependency
def get_db():
    """
    Dependency function to get a database session.
    
    Yields:
        Session: A database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Async dependency
async def get_async_db() -> AsyncSession:
    """
    Async dependency function to get a database session.
    
    Yields:
        AsyncSession: An async database session
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

def get_db_session():
    """
    Get a database session (for use outside of FastAPI dependency injection).
    
    Returns:
        Session: A database session
    """
    return SessionLocal()
