import logging
from typing import List, Dict
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue
)

from app.config import settings

logger = logging.getLogger(__name__)


class QdrantService:
    """Service for Qdrant vector database operations"""

    def __init__(self):
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port
        )
        self.collection_name = settings.qdrant_collection_name

    async def initialize_collection(self):
        """Initialize Qdrant collection if it doesn't exist"""
        try:
            collections = self.client.get_collections().collections
            collection_names = [col.name for col in collections]

            if self.collection_name not in collection_names:
                logger.info(f"Creating collection: {self.collection_name}")

                # text-embedding-3-small has 1536 dimensions
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=1536,  # text-embedding-3-small dimension
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Collection {self.collection_name} created successfully")
            else:
                logger.info(f"Collection {self.collection_name} already exists")

        except Exception as e:
            logger.error(f"Error initializing collection: {e}")
            raise

    def upsert_documents(
        self,
        document_id: str,
        chunks: List[str],
        embeddings: List[List[float]],
        metadata: Dict
    ):
        """
        Insert document chunks with embeddings into Qdrant

        Args:
            document_id: Unique document identifier
            chunks: List of text chunks
            embeddings: List of embedding vectors
            metadata: Document metadata
        """
        try:
            points = []

            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                point = PointStruct(
                    id=f"{document_id}_{idx}",
                    vector=embedding,
                    payload={
                        "document_id": document_id,
                        "chunk_id": idx,
                        "text": chunk,
                        "filename": metadata.get("filename", ""),
                        "file_type": metadata.get("file_type", ""),
                    }
                )
                points.append(point)

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(f"Upserted {len(points)} points for document {document_id}")

        except Exception as e:
            logger.error(f"Error upserting documents: {e}")
            raise

    def search(
        self,
        query_vector: List[float],
        top_k: int = 5,
        score_threshold: float = None
    ) -> List[Dict]:
        """
        Search for similar chunks in Qdrant

        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            score_threshold: Minimum similarity score

        Returns:
            List of search results with text and metadata
        """
        try:
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                score_threshold=score_threshold or settings.similarity_threshold
            )

            results = []
            for hit in search_result:
                results.append({
                    "text": hit.payload.get("text", ""),
                    "score": hit.score,
                    "document_id": hit.payload.get("document_id", ""),
                    "chunk_id": hit.payload.get("chunk_id", 0),
                    "metadata": {
                        "filename": hit.payload.get("filename", ""),
                        "file_type": hit.payload.get("file_type", "")
                    }
                })

            logger.info(f"Found {len(results)} similar chunks")
            return results

        except Exception as e:
            logger.error(f"Error searching Qdrant: {e}")
            raise

    def delete_document(self, document_id: str):
        """
        Delete all chunks of a document from Qdrant

        Args:
            document_id: Document ID to delete
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id)
                        )
                    ]
                )
            )
            logger.info(f"Deleted document {document_id}")

        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            raise

    def get_collection_info(self) -> Dict:
        """Get information about the collection"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {"error": str(e)}
