"""Eco-score endpoint."""
from fastapi import APIRouter, HTTPException, status

from backend.core.exceptions import EcoScoringError
from backend.core.logging import get_logger
from backend.models.response import EcoScoreResponse

logger = get_logger(__name__)
router = APIRouter()


@router.get(
    "/api/eco/score/{destination}",
    response_model=EcoScoreResponse,
)
async def get_eco_score(
    destination: str,
    eco_scorer = None,
) -> EcoScoreResponse:
    """Get eco-score for a destination.
    
    Args:
        destination: Destination name
        eco_scorer: Injected eco scorer
        
    Returns:
        EcoScoreResponse with detailed breakdown
        
    Raises:
        HTTPException: If scoring fails
    """
    try:
        if not eco_scorer:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Eco scorer not initialized",
            )
        
        logger.info("Calculating eco score", destination=destination)
        
        # Calculate eco score
        eco_response = eco_scorer.score(destination)
        
        logger.info(
            "Eco score calculated",
            destination=destination,
            score=eco_response.overall_score,
        )
        
        return eco_response
        
    except EcoScoringError as e:
        logger.error("Eco scoring error", destination=destination, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Eco score endpoint error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate eco score",
        )
