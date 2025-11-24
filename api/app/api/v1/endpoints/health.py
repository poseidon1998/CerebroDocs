import logging
from fastapi import APIRouter, HTTPException

from app.models.schemas import HealthResponse
from app.services.qdrant_service import QdrantService
import redis
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check the health of all services"""
    try:
        # Check Qdrant
        qdrant_service = QdrantService()
        qdrant_info = qdrant_service.get_collection_info()
        qdrant_status = "healthy" if "vectors_count" in qdrant_info else "unhealthy"

        # Check Redis
        try:
            r = redis.from_url(settings.redis_url)
            r.ping()
            redis_status = "healthy"
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            redis_status = "unhealthy"

        overall_status = "healthy" if (qdrant_status == "healthy" and redis_status == "healthy") else "degraded"

        return HealthResponse(
            status=overall_status,
            qdrant_status=qdrant_status,
            redis_status=redis_status
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
