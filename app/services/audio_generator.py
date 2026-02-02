"""
Audio generation service using kugelaudio
"""
import logging
from pathlib import Path
from typing import Optional
import torchaudio
from transformers import pipeline
from app.config import settings

logger = logging.getLogger(__name__)

class AudioGenerator:
    """Generate audio from text using kugelaudio"""
    
    def __init__(self):
        self.tts_pipeline = None
        self._load_tts_model()
    
    def _load_tts_model(self):
        """Load TTS model"""
        try:
            logger.info(f"Loading TTS model: {settings.KUGELAUDIO_MODEL}")
            
            # Initialize TTS pipeline
            # Note: kugelaudio might require specific implementation
            # This is a placeholder - adjust based on actual kugelaudio API
            self.tts_pipeline = pipeline(
                "text-to-speech",
                model=settings.KUGELAUDIO_MODEL,
                token=settings.HUGGINGFACE_TOKEN
            )
            
            logger.info("TTS model loaded successfully")
        
        except Exception as e:
            logger.warning(f"Error loading TTS model (will fallback): {str(e)}")
            # Fallback to gTTS or espeak for testing
            self.tts_pipeline = None
    
    async def generate_audio(
        self,
        text: str,
        voice: str = "female",
        output_path: Optional[str] = None
    ) -> str:
        """
        Generate audio from text
        
        Args:
            text: Text to convert to speech
            voice: Voice gender (female/male)
            output_path: Path to save audio file
        
        Returns:
            Path to generated audio file
        """
        try:
            if output_path is None:
                output_path = Path(settings.OUTPUT_DIR) / f"podcast_{id(self)}.wav"
            else:
                output_path = Path(output_path)
            
            logger.info(f"Generating audio with {voice} voice")
            
            if self.tts_pipeline is not None:
                # Use kugelaudio TTS
                result = self.tts_pipeline(
                    text,
                    forward_params={
                        "speaker": "female" if voice == "female" else "male"
                    }
                )
                
                # Save audio
                audio_data = result["audio"]
                torchaudio.save(str(output_path), audio_data[0], result["sampling_rate"])
            else:
                # Fallback implementation (for testing/development)
                await self._generate_audio_fallback(text, voice, str(output_path))
            
            logger.info(f"Audio saved to {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating audio: {str(e)}")
            raise
    
    async def _generate_audio_fallback(self, text: str, voice: str, output_path: str):
        """Fallback audio generation for testing"""
        try:
            import subprocess
            
            logger.info("Using fallback TTS (espeak)")
            
            # Use espeak-ng for fallback
            cmd = [
                "espeak-ng",
                "-v", "hu",  # Hungarian
                "-f", "-",
                "-w", output_path,
                text
            ]
            
            # This requires espeak-ng installed
            # subprocess.run(cmd, check=True)
            logger.warning("Fallback TTS not fully implemented - install espeak-ng for audio generation")
        
        except Exception as e:
            logger.error(f"Fallback audio generation failed: {str(e)}")
            # Create silent audio as placeholder
            import numpy as np
            duration = len(text) / 150  # Rough estimate: 150 chars per minute
            sample_rate = 22050
            samples = int(duration * sample_rate)
            
            # Generate silent audio
            silent_audio = np.zeros((1, samples), dtype=np.float32)
            torchaudio.save(output_path, silent_audio, sample_rate)
            logger.warning(f"Created placeholder silent audio: {output_path}")
