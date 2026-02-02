"""
HuggingFace model integration - Ministral and kugelaudio
"""
import logging
import torch
from typing import Optional
from transformers import AutoModelForCausalLM, AutoTokenizer
from app.config import settings

logger = logging.getLogger(__name__)

class ModelManager:
    """Manage HuggingFace model loading and inference"""
    
    _instance = None
    _ministral_model = None
    _ministral_tokenizer = None
    _device = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = True
            self._setup_device()
    
    def _setup_device(self):
        """Setup GPU/CPU device"""
        self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self._device}")
        
        if torch.cuda.is_available():
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            logger.info(f"GPU memory: {gpu_memory:.2f} GB")
    
    def load_ministral(self):
        """Load Ministral model for text generation"""
        if self._ministral_model is not None:
            return self._ministral_model, self._ministral_tokenizer
        
        try:
            logger.info(f"Loading Ministral model: {settings.MINISTRAL_MODEL}")
            
            self._ministral_tokenizer = AutoTokenizer.from_pretrained(
                settings.MINISTRAL_MODEL,
                token=settings.HUGGINGFACE_TOKEN
            )
            
            self._ministral_model = AutoModelForCausalLM.from_pretrained(
                settings.MINISTRAL_MODEL,
                torch_dtype=torch.float16,
                device_map="auto",
                token=settings.HUGGINGFACE_TOKEN
            )
            
            self._ministral_model.eval()
            logger.info("Ministral model loaded successfully")
            
            return self._ministral_model, self._ministral_tokenizer
        
        except Exception as e:
            logger.error(f"Error loading Ministral model: {str(e)}")
            raise
    
    def generate_summary(self, text: str, style: str, max_length: int = 1000) -> str:
        """
        Generate summary using Ministral
        
        Args:
            text: Input text to summarize
            style: Summary style (academic, casual, journalistic, storytelling, technical)
            max_length: Maximum length of generated summary
        
        Returns:
            Generated summary
        """
        try:
            model, tokenizer = self.load_ministral()
            
            # Create prompt based on style
            prompts = {
                "academic": f"Provide an academic summary of the following text in Hungarian:\n{text[:2000]}\n\nAcademic Summary:",
                "casual": f"Summarize this in a casual, friendly way in Hungarian:\n{text[:2000]}\n\nCasual Summary:",
                "journalistic": f"Write a journalistic summary of the following in Hungarian:\n{text[:2000]}\n\nJournalistic Summary:",
                "storytelling": f"Tell this as a story in Hungarian:\n{text[:2000]}\n\nStory:",
                "technical": f"Provide a technical summary of the following in Hungarian:\n{text[:2000]}\n\nTechnical Summary:",
            }
            
            prompt = prompts.get(style, prompts["casual"])
            
            logger.info(f"Generating {style} summary (max {max_length} tokens)")
            
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
            inputs = {k: v.to(self._device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id
                )
            
            summary = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the summary part
            if "Summary:" in summary:
                summary = summary.split("Summary:")[-1].strip()
            elif "Story:" in summary:
                summary = summary.split("Story:")[-1].strip()
            
            logger.info(f"Generated summary: {len(summary)} characters")
            return summary
        
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            raise
    
    def unload_models(self):
        """Unload models from memory"""
        self._ministral_model = None
        self._ministral_tokenizer = None
        torch.cuda.empty_cache()
        logger.info("Models unloaded")
