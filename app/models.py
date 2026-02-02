"""
Data models for Podcast Creator
"""
from pydantic import BaseModel, Field
from typing import Literal, Optional
from enum import Enum

class VoiceType(str, Enum):
    FEMALE = "female"
    MALE = "male"

class SummaryStyle(str, Enum):
    ACADEMIC = "academic"
    CASUAL = "casual"
    JOURNALISTIC = "journalistic"
    STORYTELLING = "storytelling"
    TECHNICAL = "technical"

class InputType(str, Enum):
    TEXT = "text"
    URL = "url"
    PDF = "pdf"
    DOC = "doc"

class PodcastRequest(BaseModel):
    """Podcast generation request"""
    input_type: InputType = Field(..., description="Type of input: text, url, pdf, or doc")
    input_data: str = Field(..., description="Actual input (text, URL, or file path)")
    voice: VoiceType = Field(default=VoiceType.FEMALE, description="Voice gender")
    summary_style: SummaryStyle = Field(default=SummaryStyle.casual, description="Summary style")
    title: Optional[str] = Field(None, description="Optional podcast title")
    
    class Config:
        schema_extra = {
            "example": {
                "input_type": "text",
                "input_data": "Lorem ipsum dolor sit amet...",
                "voice": "female",
                "summary_style": "casual",
                "title": "My Podcast"
            }
        }

class PodcastResponse(BaseModel):
    """Podcast generation response"""
    job_id: str
    status: str
    message: str
    estimated_duration: int  # seconds

class PodcastStatusResponse(BaseModel):
    """Podcast generation status"""
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: float  # 0-100
    output_file: Optional[str] = None
    error: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
