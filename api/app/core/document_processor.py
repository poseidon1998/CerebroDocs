import os
import uuid
from typing import List, Dict
from pathlib import Path
import logging

import fitz  # PyMuPDF
from docx import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.config import settings

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents: parse and chunk text"""

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def process_document(self, file_path: str, filename: str) -> Dict:
        """
        Process a document: extract text, chunk it, and return metadata

        Args:
            file_path: Path to the uploaded file
            filename: Original filename

        Returns:
            Dict with document_id, filename, chunks, and metadata
        """
        logger.info(f"Processing document: {filename}")

        # Generate unique document ID
        document_id = str(uuid.uuid4())

        # Extract text based on file type
        file_extension = Path(filename).suffix.lower()

        if file_extension == '.pdf':
            text = self._extract_text_from_pdf(file_path)
        elif file_extension in ['.docx', '.doc']:
            text = self._extract_text_from_docx(file_path)
        elif file_extension in ['.txt', '.md']:
            text = self._extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")

        logger.info(f"Extracted {len(text)} characters from {filename}")

        # Chunk the text
        chunks = self.text_splitter.split_text(text)
        logger.info(f"Created {len(chunks)} chunks from {filename}")

        return {
            "document_id": document_id,
            "filename": filename,
            "chunks": chunks,
            "metadata": {
                "total_chars": len(text),
                "chunk_count": len(chunks),
                "file_type": file_extension
            }
        }

    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using PyMuPDF"""
        text = ""
        try:
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise
        return text

    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise
        return text

    def _extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT/MD files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            raise
        return text
