import logging
from typing import List
from openai import OpenAI

from app.config import settings

logger = logging.getLogger(__name__)


class OpenAIService:
    """Service for OpenAI API interactions"""

    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.embedding_model = settings.openai_embedding_model
        self.chat_model = settings.openai_model
        self.temperature = settings.openai_temperature

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts

        Args:
            texts: List of text strings to embed

        Returns:
            List of embedding vectors
        """
        try:
            logger.info(f"Generating embeddings for {len(texts)} texts")

            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=texts
            )

            embeddings = [item.embedding for item in response.data]
            logger.info(f"Successfully generated {len(embeddings)} embeddings")

            return embeddings

        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text

        Args:
            text: Text string to embed

        Returns:
            Embedding vector
        """
        embeddings = self.generate_embeddings([text])
        return embeddings[0]

    def generate_response(self, prompt: str, context: str) -> str:
        """
        Generate a response using GPT model

        Args:
            prompt: User's question
            context: Retrieved context from RAG

        Returns:
            Generated answer
        """
        try:
            system_message = """You are a helpful assistant that answers questions based on the provided context.
If the context doesn't contain enough information to answer the question, say so clearly.
Always base your answers on the context provided."""

            user_message = f"""Context:
{context}

Question: {prompt}

Answer:"""

            logger.info(f"Generating response for question: {prompt[:100]}...")

            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                temperature=self.temperature
            )

            answer = response.choices[0].message.content
            logger.info("Successfully generated response")

            return answer

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
