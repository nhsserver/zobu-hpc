from PyPDF2 import PdfReader
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)

class DocumentProcessor:
    @staticmethod
    async def process_pdf(file_path: str) -> Optional[str]:
        """Extract text from PDF"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n\n"
            return text.strip()
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return None
    
    @staticmethod
    async def process_txt(file_path: str) -> Optional[str]:
        """Read text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"TXT processing failed: {e}")
            return None
    
    @staticmethod
    async def process_document(file_path: str, file_type: str) -> Optional[str]:
        """Process document based on type"""
        if file_type == "pdf":
            return await DocumentProcessor.process_pdf(file_path)
        elif file_type in ["txt", "md"]:
            return await DocumentProcessor.process_txt(file_path)
        else:
            logger.error(f"Unsupported file type: {file_type}")
            return None

document_processor = DocumentProcessor()