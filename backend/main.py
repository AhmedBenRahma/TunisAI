"""FastAPI application factory and configuration."""
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import chat, destinations, eco, health, itinerary
from backend.core.config import settings
from backend.core.logging import get_logger, setup_logging
from backend.services.eco_scorer import EcoScorer
from backend.services.ingestion import KnowledgeBaseIngestion
from backend.services.itinerary_engine import ItineraryEngine
from backend.services.maps_service import MapsService
from backend.services.rag_pipeline import RAGPipeline
from backend.services.vector_store import VectorStoreManager
from backend.services.weather_service import WeatherService

logger = get_logger(__name__)

# Global service instances
vectorstore_manager: VectorStoreManager | None = None
rag_pipeline: RAGPipeline | None = None
itinerary_engine: ItineraryEngine | None = None
eco_scorer: EcoScorer | None = None
maps_service: MapsService | None = None
weather_service: WeatherService | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """FastAPI lifespan context manager for startup/shutdown.
    
    Args:
        app: FastAPI application instance
        
    Yields:
        After initialization completes
    """
    global vectorstore_manager, rag_pipeline, itinerary_engine, eco_scorer
    global maps_service, weather_service

    # Startup
    logger.info("TunisAI starting up...")

    try:
        # Initialize logging
        setup_logging()
        logger.info("Logging configured")

        # Initialize vector store
        vectorstore_manager = VectorStoreManager()
        logger.info("Vector store manager initialized")

        # Try to load existing vectorstore
        if not vectorstore_manager.load():
            logger.info("No existing vectorstore found, ingesting knowledge base...")

            # Ingest knowledge base
            ingestion = KnowledgeBaseIngestion(vectorstore_manager)
            chunk_count = ingestion.ingest()
            logger.info(f"Knowledge base ingested successfully: {chunk_count} chunks")
        else:
            logger.info("Vector store loaded successfully")

        # Initialize services
        rag_pipeline = RAGPipeline(vectorstore_manager)
        logger.info("RAG pipeline initialized")

        eco_scorer = EcoScorer(vectorstore_manager)
        logger.info("Eco scorer initialized")

        itinerary_engine = ItineraryEngine(vectorstore_manager, eco_scorer)
        logger.info("Itinerary engine initialized")

        maps_service = MapsService()
        logger.info("Maps service initialized")

        weather_service = WeatherService()
        logger.info("Weather service initialized")

        logger.info("✓ TunisAI startup completed successfully")

    except Exception as e:
        logger.error("Startup failed", error=str(e))
        raise

    # Yield control to FastAPI
    yield

    # Shutdown
    logger.info("TunisAI shutting down...")
    try:
        if vectorstore_manager:
            vectorstore_manager.save()
            logger.info("Vector store saved")

        logger.info("✓ TunisAI shutdown completed")
    except Exception as e:
        logger.error("Shutdown error", error=str(e))


def create_app() -> FastAPI:
    """Create and configure FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        description="AI-powered travel companion for Tunisia with RAG, eco-scoring, and itinerary generation",
        lifespan=lifespan,
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Dependency injection for services
    async def get_vectorstore_manager():
        return vectorstore_manager

    async def get_rag_pipeline():
        return rag_pipeline

    async def get_itinerary_engine():
        return itinerary_engine

    async def get_eco_scorer():
        return eco_scorer

    app.dependency_overrides[
        type("VectorStoreManager", (), {})
    ] = get_vectorstore_manager
    app.dependency_overrides[type("RAGPipeline", (), {})] = get_rag_pipeline
    app.dependency_overrides[
        type("ItineraryEngine", (), {})
    ] = get_itinerary_engine
    app.dependency_overrides[type("EcoScorer", (), {})] = get_eco_scorer

    # Include routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(chat.router, tags=["Chat"])
    app.include_router(itinerary.router, tags=["Itinerary"])
    app.include_router(destinations.router, tags=["Destinations"])
    app.include_router(eco.router, tags=["Eco-Scoring"])

    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with API information."""
        return {
            "name": "TunisAI",
            "version": settings.api_version,
            "description": "Smart Tunisia Travel Companion",
            "docs": "/docs",
            "health": "/api/health",
        }

    logger.info("FastAPI application created")

    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    logger.info("Starting uvicorn server")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_config=None,
    )
