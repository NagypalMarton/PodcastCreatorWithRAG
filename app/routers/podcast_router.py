"""
Routers for podcast endpoints
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Query
from typing import Optional
import logging
from app.models import PodcastRequest, PodcastResponse, PodcastStatusResponse, InputType
from app.services.podcast_service import PodcastService

router = APIRouter()
logger = logging.getLogger(__name__)
podcast_service = PodcastService()

@router.post("/podcast/generate", response_model=PodcastResponse)
async def generate_podcast(
    request: PodcastRequest,
    background_tasks: BackgroundTasks
):
    """
    Generate a podcast from various input sources
    
    - **input_type**: text, url, pdf, or doc
    - **voice**: female or male
    - **summary_style**: academic, casual, journalistic, storytelling, technical
    """
    try:
        # Validate input
        if not request.input_data:
            raise HTTPException(status_code=400, detail="input_data cannot be empty")
        
        # Create job
        job_id = podcast_service.create_job(
            input_type=request.input_type,
            input_data=request.input_data,
            voice=request.voice,
            summary_style=request.summary_style,
            title=request.title
        )
        
        # Start processing in background
        background_tasks.add_task(
            podcast_service.process_podcast,
            job_id,
            request.input_type,
            request.input_data,
            request.voice,
            request.summary_style,
            request.title
        )
        
        return PodcastResponse(
            job_id=job_id,
            status="pending",
            message="Podcast generation started",
            estimated_duration=300  # 5 minutes estimate
        )
    except Exception as e:
        logger.error(f"Error generating podcast: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/podcast/status/{job_id}", response_model=PodcastStatusResponse)
async def get_podcast_status(job_id: str):
    """Get the status of a podcast generation job"""
    try:
        status = podcast_service.get_job_status(job_id)
        if not status:
            raise HTTPException(status_code=404, detail="Job not found")
        return status
    except Exception as e:
        logger.error(f"Error retrieving job status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/podcast/download/{job_id}")
async def download_podcast(job_id: str):
    """Download the generated podcast audio file"""
    try:
        file_path = podcast_service.get_output_file(job_id)
        if not file_path:
            raise HTTPException(status_code=404, detail="Podcast file not found")
        
        from fastapi.responses import FileResponse
        return FileResponse(
            path=file_path,
            filename=f"podcast_{job_id}.wav",
            media_type="audio/wav"
        )
    except Exception as e:
        logger.error(f"Error downloading podcast: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/podcast/styles")
async def get_summary_styles():
    """Get available summary styles"""
    from app.config import settings
    return {
        "styles": settings.SUMMARY_STYLES,
        "voices": settings.VOICE_STYLES
    }
