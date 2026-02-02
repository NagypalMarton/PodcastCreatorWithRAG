"""
Podcast service - main business logic
"""
import logging
import uuid
from datetime import datetime
from typing import Optional, Dict
from pathlib import Path

logger = logging.getLogger(__name__)

class PodcastService:
    def __init__(self):
        self.jobs: Dict[str, dict] = {}  # In-memory job tracking
        
    def create_job(self, input_type, input_data, voice, summary_style, title=None) -> str:
        """Create a new podcast generation job"""
        job_id = str(uuid.uuid4())
        
        self.jobs[job_id] = {
            "job_id": job_id,
            "status": "pending",
            "progress": 0,
            "input_type": input_type,
            "input_data": input_data,
            "voice": voice,
            "summary_style": summary_style,
            "title": title,
            "output_file": None,
            "error": None,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        
        logger.info(f"Created job {job_id}")
        return job_id
    
    async def process_podcast(self, job_id, input_type, input_data, voice, summary_style, title=None):
        """Process podcast generation (background task)"""
        try:
            self.jobs[job_id]["status"] = "processing"
            self.jobs[job_id]["progress"] = 10
            
            logger.info(f"Processing job {job_id}")
            
            # TODO: Implement actual processing
            # 1. Parse input based on input_type
            # 2. Generate summary with Ministral
            # 3. Generate audio with kugelaudio
            # 4. Save output
            
            self.jobs[job_id]["status"] = "completed"
            self.jobs[job_id]["progress"] = 100
            self.jobs[job_id]["completed_at"] = datetime.now().isoformat()
            self.jobs[job_id]["output_file"] = f"outputs/podcast_{job_id}.wav"
            
            logger.info(f"Completed job {job_id}")
        except Exception as e:
            logger.error(f"Error processing job {job_id}: {str(e)}")
            self.jobs[job_id]["status"] = "failed"
            self.jobs[job_id]["error"] = str(e)
    
    def get_job_status(self, job_id: str):
        """Get the status of a job"""
        if job_id not in self.jobs:
            return None
        
        job = self.jobs[job_id]
        return {
            "job_id": job["job_id"],
            "status": job["status"],
            "progress": job["progress"],
            "output_file": job["output_file"],
            "error": job["error"],
            "created_at": job["created_at"],
            "completed_at": job["completed_at"]
        }
    
    def get_output_file(self, job_id: str) -> Optional[str]:
        """Get the output file path for a job"""
        if job_id not in self.jobs:
            return None
        
        job = self.jobs[job_id]
        if job["status"] != "completed" or not job["output_file"]:
            return None
        
        file_path = Path(job["output_file"])
        if file_path.exists():
            return str(file_path)
        
        return None
