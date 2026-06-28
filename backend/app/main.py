"""FastAPI main application for FormForge AI"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import (
    API_TITLE,
    API_DESCRIPTION,
    API_VERSION,
    CORS_ORIGINS,
    CORS_CREDENTIALS,
    CORS_METHODS,
    CORS_HEADERS,
    UPLOAD_PATH,
    OUTPUT_PATH,
    LOG_LEVEL
)
from app.database import init_db, get_db
from app.api.routes import router
from app.services.ai import ai_service
from app.schemas.form_schema import HealthResponse


# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage app lifecycle - startup and shutdown events
    """
    # Startup
    logger.info("Starting FormForge AI Backend...")
    
    # Create required directories
    UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    logger.info(f"Upload directory: {UPLOAD_PATH}")
    logger.info(f"Output directory: {OUTPUT_PATH}")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Check AI service connection
    try:
        if ai_service.check_connection():
            logger.info("Connected to Ollama successfully")
            available_models = ai_service.get_available_models()
            logger.info(f"Available models: {available_models}")
        else:
            logger.warning("Could not connect to Ollama - AI features may not work")
    except Exception as e:
        logger.warning(f"Could not initialize Ollama connection: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down FormForge AI Backend...")


# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    lifespan=lifespan
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_CREDENTIALS,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)


# Add exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "status_code": 500
        }
    )


# Include routers
app.include_router(router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": API_TITLE,
        "description": API_DESCRIPTION,
        "version": API_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    # Check database
    db_status = "healthy"
    try:
        db = next(get_db())
        db.close()
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
    
    # Check Ollama
    ai_status = "healthy" if ai_service.check_connection() else "unavailable"
    
    return HealthResponse(
        status="healthy",
        service=API_TITLE,
        database=db_status,
        version=API_VERSION
    )


# Ready endpoint
@app.get("/ready")
async def ready():
    """Readiness check - returns 200 only when fully ready"""
    # Check critical services
    try:
        # Check database
        db = next(get_db())
        db.close()
        
        # Check AI service (optional but recommended)
        if not ai_service.check_connection():
            logger.warning("AI service not available")
        
        return {
            "status": "ready",
            "service": API_TITLE
        }
    except Exception as e:
        logger.error(f"Service not ready: {e}")
        raise HTTPException(
            status_code=503,
            detail="Service not ready"
        )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Called when application starts"""
    logger.info(f"Application started - {API_TITLE} v{API_VERSION}")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Called when application shuts down"""
    logger.info("Application shut down")


if __name__ == "__main__":
    import uvicorn
    from app.config import HOST, PORT, RELOAD
    
    uvicorn.run(
        "app.main:app",
        host=HOST,
        port=PORT,
        reload=RELOAD,
        log_level=LOG_LEVEL.lower()
    )
