import os
import shutil
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path

from app.models.schemas import DocumentUploadResponse
from app.core.document_processor import DocumentProcessor
from app.services.openai_service import OpenAIService
from app.services.qdrant_service import QdrantService
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
document_processor = DocumentProcessor()
openai_service = OpenAIService()
qdrant_service = QdrantService()

# Ensure upload directory exists
UPLOAD_DIR = Path("/app/data/documents")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document

    - Accepts PDF, DOCX, TXT, MD files
    - Extracts text, chunks it, generates embeddings
    - Stores in Qdrant vector database
    """
    try:
        # Validate file type
        file_extension = Path(file.filename).suffix.lower()
        allowed_extensions = ['.pdf', '.docx', '.doc', '.txt', '.md']

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )

        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > settings.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.max_file_size / 1024 / 1024}MB"
            )

        logger.info(f"Uploading file: {file.filename} ({file_size} bytes)")

        # Save uploaded file temporarily
        temp_file_path = UPLOAD_DIR / file.filename
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Process document (extract text and chunk)
        processed_doc = document_processor.process_document(
            str(temp_file_path),
            file.filename
        )

        document_id = processed_doc["document_id"]
        chunks = processed_doc["chunks"]
        metadata = processed_doc["metadata"]

        # Generate embeddings for all chunks
        logger.info(f"Generating embeddings for {len(chunks)} chunks...")
        embeddings = openai_service.generate_embeddings(chunks)

        # Store in Qdrant
        logger.info(f"Storing {len(chunks)} chunks in Qdrant...")
        metadata["filename"] = file.filename
        qdrant_service.upsert_documents(
            document_id=document_id,
            chunks=chunks,
            embeddings=embeddings,
            metadata=metadata
        )

        logger.info(f"Document {document_id} processed successfully")

        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            message="Document uploaded and processed successfully",
            chunks_created=len(chunks)
        )

    except Exception as e:
        logger.error(f"Error processing document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Clean up temporary file
        if temp_file_path.exists():
            os.remove(temp_file_path)


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and all its chunks from the vector database"""
    try:
        qdrant_service.delete_document(document_id)
        return {"message": f"Document {document_id} deleted successfully"}

    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))
