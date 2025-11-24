import logging
from typing import Dict, List

from app.services.openai_service import OpenAIService
from app.services.qdrant_service import QdrantService
from app.config import settings

logger = logging.getLogger(__name__)


class RAGPipeline:
    """RAG (Retrieval-Augmented Generation) pipeline"""

    def __init__(self):
        self.openai_service = OpenAIService()
        self.qdrant_service = QdrantService()

    async def query(self, question: str, top_k: int = None) -> Dict:
        """
        Execute RAG query: retrieve relevant chunks and generate answer

        Args:
            question: User's question
            top_k: Number of chunks to retrieve (default from settings)

        Returns:
            Dict with answer and retrieved chunks
        """
        try:
            # Use default top_k if not provided
            if top_k is None:
                top_k = settings.top_k_results

            logger.info(f"Processing RAG query: {question[:100]}...")

            # Step 1: Generate embedding for the question
            logger.info("Generating question embedding...")
            question_embedding = self.openai_service.generate_embedding(question)

            # Step 2: Retrieve relevant chunks from Qdrant
            logger.info(f"Retrieving top {top_k} relevant chunks...")
            retrieved_chunks = self.qdrant_service.search(
                query_vector=question_embedding,
                top_k=top_k
            )

            if not retrieved_chunks:
                logger.warning("No relevant chunks found")
                return {
                    "answer": "I couldn't find any relevant information to answer your question.",
                    "retrieved_chunks": []
                }

            # Step 3: Prepare context from retrieved chunks
            context = self._prepare_context(retrieved_chunks)
            logger.info(f"Prepared context with {len(retrieved_chunks)} chunks")

            # Step 4: Generate answer using LLM
            logger.info("Generating answer...")
            answer = self.openai_service.generate_response(question, context)

            logger.info("RAG query completed successfully")

            return {
                "answer": answer,
                "retrieved_chunks": retrieved_chunks
            }

        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}")
            raise

    def _prepare_context(self, chunks: List[Dict]) -> str:
        """
        Prepare context string from retrieved chunks

        Args:
            chunks: List of retrieved chunks with metadata

        Returns:
            Formatted context string
        """
        context_parts = []

        for idx, chunk in enumerate(chunks, 1):
            source = chunk['metadata'].get('filename', 'Unknown')
            text = chunk['text']
            score = chunk['score']

            context_part = f"[Source {idx}: {source} (relevance: {score:.2f})]\n{text}\n"
            context_parts.append(context_part)

        return "\n".join(context_parts)
