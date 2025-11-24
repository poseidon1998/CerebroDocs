import logging
from fastapi import APIRouter, HTTPException
from datetime import datetime

from app.models.schemas import QueryRequest, QueryResponse, RetrievedChunk
from app.core.rag_pipeline import RAGPipeline

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query documents using RAG

    - Takes a question as input
    - Retrieves relevant chunks from vector database
    - Generates an answer using GPT model with context
    """
    try:
        logger.info(f"Received query: {request.question}")

        # Execute RAG pipeline
        result = await rag_pipeline.query(
            question=request.question,
            top_k=request.top_k
        )

        # Format retrieved chunks
        retrieved_chunks = [
            RetrievedChunk(
                text=chunk["text"],
                score=chunk["score"],
                document_id=chunk["document_id"],
                chunk_id=chunk["chunk_id"],
                metadata=chunk["metadata"]
            )
            for chunk in result["retrieved_chunks"]
        ]

        return QueryResponse(
            question=request.question,
            answer=result["answer"],
            retrieved_chunks=retrieved_chunks,
            timestamp=datetime.utcnow()
        )

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))
