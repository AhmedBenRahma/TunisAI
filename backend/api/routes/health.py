"""Health check endpoint."""
import time

from fastapi import APIRouter

from backend.core.logging import get_logger
from backend.models.response import HealthCheckResponse

logger = get_logger(__name__)
router = APIRouter()

# Track startup time
STARTUP_TIME = time.time()


@router.get("/api/health", response_model=HealthCheckResponse)
async def health_check(vectorstore_manager = None) -> HealthCheckResponse:
    """Health check endpoint with vectorstore status.
    
    Args:
        vectorstore_manager: Injected vector store manager
        
    Returns:
        HealthCheckResponse with service status
    """
    try:
        vectorstore_loaded = False
        destinations_indexed = 0
        
        if vectorstore_manager:
            vectorstore_loaded = vectorstore_manager.is_loaded()
            destinations_indexed = vectorstore_manager.get_chunk_count()
        
        uptime = time.time() - STARTUP_TIME
        
        # Determine overall status
        status = "healthy"
        if not vectorstore_loaded:
            status = "degraded"
        
        logger.info("Health check performed", status=status)
        
        return HealthCheckResponse(
            status=status,
            vectorstore_loaded=vectorstore_loaded,
            destinations_indexed=destinations_indexed,
            model="gpt-4o-mini",
            uptime_seconds=uptime,
        )
        
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return HealthCheckResponse(
            status="unhealthy",
            vectorstore_loaded=False,
            destinations_indexed=0,
            model="gpt-4o-mini",
            uptime_seconds=time.time() - STARTUP_TIME,
        )
