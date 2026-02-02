"""
Input format handler - supports text, URL, PDF, DOC
"""
import logging
from typing import Optional
from pathlib import Path
import requests
import pdfplumber
from docx import Document
from app.config import settings
from app.models import InputType

logger = logging.getLogger(__name__)

class InputHandler:
    """Handle various input formats and extract text"""
    
    @staticmethod
    async def process_input(input_type: InputType, input_data: str) -> str:
        """
        Process input based on type and return extracted text
        
        Args:
            input_type: Type of input (text, url, pdf, doc)
            input_data: The actual input data
        
        Returns:
            Extracted text
        """
        if input_type == InputType.TEXT:
            return InputHandler._process_text(input_data)
        elif input_type == InputType.URL:
            return await InputHandler._process_url(input_data)
        elif input_type == InputType.PDF:
            return InputHandler._process_pdf(input_data)
        elif input_type == InputType.DOC:
            return InputHandler._process_doc(input_data)
        else:
            raise ValueError(f"Unsupported input type: {input_type}")
    
    @staticmethod
    def _process_text(text: str) -> str:
        """Process plain text input"""
        logger.info(f"Processing text input: {len(text)} characters")
        
        # Validate length
        if len(text) > settings.MAX_INPUT_LENGTH:
            logger.warning(f"Text truncated from {len(text)} to {settings.MAX_INPUT_LENGTH}")
            text = text[:settings.MAX_INPUT_LENGTH]
        
        return text.strip()
    
    @staticmethod
    async def _process_url(url: str) -> str:
        """Process URL input - extract text from webpage"""
        logger.info(f"Processing URL: {url}")
        
        try:
            # Validate URL
            if not url.startswith(('http://', 'https://')):
                raise ValueError("Invalid URL format")
            
            # Fetch content
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Simple HTML text extraction (consider using beautifulsoup4 for production)
            from html.parser import HTMLParser
            
            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip = False
                
                def handle_starttag(self, tag, attrs):
                    if tag in ['script', 'style']:
                        self.skip = True
                
                def handle_endtag(self, tag):
                    if tag in ['script', 'style']:
                        self.skip = False
                
                def handle_data(self, data):
                    if not self.skip:
                        text = data.strip()
                        if text:
                            self.text.append(text)
            
            extractor = TextExtractor()
            extractor.feed(response.text)
            text = ' '.join(extractor.text)
            
            logger.info(f"Extracted {len(text)} characters from URL")
            return InputHandler._process_text(text)
        
        except Exception as e:
            logger.error(f"Error processing URL: {str(e)}")
            raise
    
    @staticmethod
    def _process_pdf(file_path: str) -> str:
        """Process PDF file"""
        logger.info(f"Processing PDF: {file_path}")
        
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"PDF file not found: {file_path}")
            
            text = []
            with pdfplumber.open(file_path) as pdf:
                logger.info(f"PDF has {len(pdf.pages)} pages")
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            
            extracted = '\n'.join(text)
            logger.info(f"Extracted {len(extracted)} characters from PDF")
            return InputHandler._process_text(extracted)
        
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            raise
    
    @staticmethod
    def _process_doc(file_path: str) -> str:
        """Process DOCX file"""
        logger.info(f"Processing DOCX: {file_path}")
        
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"DOC file not found: {file_path}")
            
            doc = Document(file_path)
            text = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text.append(para.text)
            
            # Extract table content
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text for cell in row.cells]
                    text.append(' '.join(row_text))
            
            extracted = '\n'.join(text)
            logger.info(f"Extracted {len(extracted)} characters from DOCX")
            return InputHandler._process_text(extracted)
        
        except Exception as e:
            logger.error(f"Error processing DOCX: {str(e)}")
            raise
