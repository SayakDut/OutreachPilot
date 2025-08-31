"""Main FastAPI application for OutreachPilot."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config_simple import print_environment_checklist, settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("🚀 Starting OutreachPilot API...")
    
    # Validate environment on startup
    if not print_environment_checklist():
        logger.error("❌ Environment validation failed. Please check your configuration.")
        raise RuntimeError("Environment validation failed")
    
    logger.info("✅ OutreachPilot API started successfully!")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down OutreachPilot API...")


# Create FastAPI app
app = FastAPI(
    title="OutreachPilot API",
    description="AI-powered B2B email outreach platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for consistent error responses."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.status_code,
                "message": exc.detail,
                "details": None
            }
        )
    
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "Internal server error",
            "details": None
        }
    )


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "OutreachPilot API",
        "version": "0.1.0"
    }


# Import and include routers
from routers import campaigns, leads, tracking
app.include_router(campaigns.router, prefix="/api", tags=["campaigns"])
app.include_router(leads.router, prefix="/api", tags=["leads"])
app.include_router(tracking.router, tags=["tracking"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
