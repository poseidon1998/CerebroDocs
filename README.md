# CerebroDocs - RAG Application

A production-ready RAG (Retrieval-Augmented Generation) application for document processing and intelligent querying using OpenAI GPT-4o-mini and Qdrant vector database.

## Features

- **Document Processing**: Upload and process PDF, DOCX, TXT, and MD files
- **Intelligent Chunking**: Automatic text splitting with configurable overlap
- **Vector Search**: Semantic search using Qdrant vector database
- **RAG Pipeline**: Context-aware answer generation using GPT-4o-mini
- **Caching**: Redis-based caching for improved performance
- **REST API**: FastAPI-based API with automatic documentation

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
┌──────▼──────────────────┐
│    FastAPI Backend      │
│  - Document Upload      │
│  - RAG Query            │
└──────┬──────────────────┘
       │
       ├───────────┬─────────────┐
       │           │             │
┌──────▼──────┐  ┌▼────────┐  ┌▼─────────┐
│   Qdrant    │  │ OpenAI  │  │  Redis   │
│  (Vectors)  │  │ (LLM)   │  │ (Cache)  │
└─────────────┘  └─────────┘  └──────────┘
```

## Tech Stack

- **Backend**: FastAPI, Python 3.11
- **Vector DB**: Qdrant (CPU-optimized)
- **LLM**: OpenAI GPT-4o-mini
- **Embeddings**: text-embedding-3-small (1536 dimensions)
- **Cache**: Redis
- **Containerization**: Docker, Docker Compose

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key

## Quick Start

### 1. Clone and Setup

```bash
cd CerebroDocs
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` file and add your OpenAI API key:

```bash
OPENAI_API_KEY=your_actual_api_key_here
```

### 3. Build and Run

```bash
# Build images
make build

# Start all services
make up

# View logs
make logs
```

The services will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard

### 4. Test the API

#### Upload a Document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your-document.pdf"
```

Response:
```json
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "your-document.pdf",
  "message": "Document uploaded and processed successfully",
  "chunks_created": 25
}
```

#### Query Documents

```bash
curl -X POST "http://localhost:8000/api/v1/rag/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic of the document?",
    "top_k": 5
  }'
```

Response:
```json
{
  "question": "What is the main topic of the document?",
  "answer": "Based on the provided context...",
  "retrieved_chunks": [
    {
      "text": "...",
      "score": 0.85,
      "document_id": "123e4567-e89b-12d3-a456-426614174000",
      "chunk_id": 0,
      "metadata": {...}
    }
  ],
  "timestamp": "2024-01-15T10:30:00"
}
```

#### Check Health

```bash
curl "http://localhost:8000/api/v1/health"
```

## API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

Key configuration options in `.env`:

```bash
# OpenAI Settings
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_TEMPERATURE=0.7

# Document Processing
CHUNK_SIZE=512
CHUNK_OVERLAP=50
MAX_FILE_SIZE=10485760  # 10MB

# RAG Settings
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.7

# Cache
CACHE_TTL=3600  # 1 hour
```

## Makefile Commands

```bash
make help       # Show available commands
make build      # Build Docker images
make up         # Start all services
make down       # Stop all services
make logs       # View logs (all services)
make logs-api   # View API logs only
make clean      # Stop and remove volumes
make shell      # Open API container shell
```

## Project Structure

```
CerebroDocs/
├── api/                      # FastAPI application
│   ├── app/
│   │   ├── api/             # API routes
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── documents.py  # Document upload
│   │   │       │   ├── query.py      # RAG queries
│   │   │       │   └── health.py     # Health checks
│   │   │       └── router.py
│   │   ├── core/            # Core business logic
│   │   │   ├── document_processor.py
│   │   │   └── rag_pipeline.py
│   │   ├── services/        # External services
│   │   │   ├── openai_service.py
│   │   │   └── qdrant_service.py
│   │   ├── models/          # Pydantic models
│   │   │   └── schemas.py
│   │   ├── config.py        # Configuration
│   │   └── main.py          # App entry point
│   ├── Dockerfile
│   └── requirements.txt
├── data/                    # Data storage
│   ├── documents/           # Uploaded documents
│   └── processed/           # Processed data
├── docker-compose.yml       # Service orchestration
├── .env.example            # Environment template
├── Makefile                # Common commands
└── README.md               # This file
```

## Development

### Running Tests

```bash
make test
```

### Accessing Container Shell

```bash
make shell
```

### Viewing Logs

```bash
# All services
make logs

# API only
make logs-api
```

## Supported File Types

- PDF (.pdf)
- Word Documents (.docx, .doc)
- Text Files (.txt)
- Markdown (.md)

## Performance

- **Embedding Model**: text-embedding-3-small (1536 dimensions)
- **Query Latency**: ~1-3 seconds (depending on document size)
- **Vector Search**: <50ms for 100K vectors on CPU
- **Max File Size**: 10MB (configurable)

## Troubleshooting

### Services not starting

```bash
# Check logs
make logs

# Restart services
make down && make up
```

### Qdrant connection issues

```bash
# Check Qdrant dashboard
open http://localhost:6333/dashboard

# Verify Qdrant is running
docker ps | grep qdrant
```

### OpenAI API errors

- Verify your API key in `.env`
- Check your OpenAI account has credits
- Review API logs: `make logs-api`

## Next Steps

- Add Celery workers for async document processing
- Implement Streamlit UI for easy interaction
- Add user authentication
- Implement document management features
- Add evaluation metrics (RAGAS)
- Set up Prometheus + Grafana monitoring

## License

MIT

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
