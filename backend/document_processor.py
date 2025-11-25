import logging
from pathlib import Path
import aiofiles
from typing import Optional

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Process various document types for RAG ingestion"""

    async def process_document(self, file_path: str, file_type: str) -> Optional[str]:
        """Process document and extract text content"""
        try:
            if file_type in ['txt', 'md', 'log', 'conf', 'cfg', 'ini']:
                return await self._process_text_file(file_path)
            elif file_type in ['pdf']:
                return await self._process_pdf(file_path)
            elif file_type in ['doc', 'docx']:
                return await self._process_word(file_path)
            else:
                logger.warning(f"Unsupported file type: {file_type}")
                return await self._process_text_file(file_path)  # Try as text
        except Exception as e:
            logger.error(f"Document processing error: {e}")
            return None

    async def _process_text_file(self, file_path: str) -> str:
        """Read plain text file"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = await f.read()
                return content
        except Exception as e:
            logger.error(f"Failed to read text file: {e}")
            return ""

    async def _process_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        try:
            # Try with PyPDF2 first
            try:
                import PyPDF2
                text = ""
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                return text
            except ImportError:
                logger.warning("PyPDF2 not installed, using fallback")
                return await self._process_text_file(file_path)
        except Exception as e:
            logger.error(f"PDF processing error: {e}")
            return ""

    async def _process_word(self, file_path: str) -> str:
        """Extract text from Word document"""
        try:
            # Try with python-docx
            try:
                import docx
                doc = docx.Document(file_path)
                text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                return text
            except ImportError:
                logger.warning("python-docx not installed, using fallback")
                return await self._process_text_file(file_path)
        except Exception as e:
            logger.error(f"Word document processing error: {e}")
            return ""

# Global instance
document_processor = DocumentProcessor()


