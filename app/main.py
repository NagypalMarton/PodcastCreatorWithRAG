from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import logging
import os
from pathlib import Path

from app.routers import podcast_router
from app.config import settings

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Create directories if they don't exist
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="Podcast Creator with RAG",
    description="Hungarian podcast generator from text, URL, PDF, or DOC files",
    version="1.0.0"
)

# Include routers
app.include_router(podcast_router.router, prefix="/api/v1", tags=["podcast"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint with API documentation"""
    return {
        "message": "Podcast Creator with RAG",
        "docs": "/docs",
        "health": "/health"
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Podcast Creator application...")
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")
    logger.info(f"Output directory: {settings.OUTPUT_DIR}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Podcast Creator application...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
