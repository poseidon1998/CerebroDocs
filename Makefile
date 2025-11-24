.PHONY: help build up down logs clean test

help:
	@echo "CerebroDocs - RAG Application"
	@echo ""
	@echo "Available commands:"
	@echo "  make build    - Build Docker images"
	@echo "  make up       - Start all services"
	@echo "  make down     - Stop all services"
	@echo "  make logs     - View logs (all services)"
	@echo "  make logs-api - View API logs only"
	@echo "  make clean    - Stop services and remove volumes"
	@echo "  make test     - Run tests"
	@echo "  make shell    - Open API container shell"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services started!"
	@echo "API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo "Qdrant Dashboard: http://localhost:6333/dashboard"

down:
	docker-compose down

logs:
	docker-compose logs -f

logs-api:
	docker-compose logs -f api

clean:
	docker-compose down -v
	@echo "Volumes removed. Data cleared!"

test:
	docker-compose exec api pytest -v

shell:
	docker-compose exec api /bin/bash
