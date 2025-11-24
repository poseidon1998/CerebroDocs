from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.config import settings
from app.api.v1.router import api_router

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="CerebroDocs RAG API",
    description="Document processing and RAG query API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting CerebroDocs API...")

    # Initialize Qdrant collection
    from app.services.qdrant_service import QdrantService
    qdrant = QdrantService()
    await qdrant.initialize_collection()

    logger.info("CerebroDocs API started successfully!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down CerebroDocs API...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "CerebroDocs RAG API",
        "version": "1.0.0",
        "docs": "/docs"
    }
