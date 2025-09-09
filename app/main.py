from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from typing import Optional
import uvicorn
import logging
import os

from app.core.config import settings
from app.api.v1.api import api_router
from app.db.init_db import init_db
from app.db.base_class import Base
from app.db.session import SessionLocal

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API for the Project Management Application",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Set up CORS middleware
if settings.BACKEND_CORS_ORIGINS:
    from fastapi.middleware.cors import CORSMiddleware
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Add HTTPS redirect middleware in production
if not settings.DEBUG:
    app.add_middleware(HTTPSRedirectMiddleware)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Mount static files if needed
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize services when the application starts."""
    logger.info("Application startup: Initializing services...")
    
    # Initialize database
    try:
        from app.db.init_db import init_db
        await init_db()
        logger.info("Database initialization completed successfully.")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources when the application shuts down."""
    logger.info("Application shutdown: Cleaning up resources...")

@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint that provides API information."""
    return {
        "message": "Welcome to the Project Management API",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0",
    }

@app.get("/health", include_in_schema=False)
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "ok"}

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login/access-token"
)

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
