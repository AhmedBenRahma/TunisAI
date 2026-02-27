"""Itinerary generation endpoint."""
from fastapi import APIRouter, HTTPException, status

from backend.core.exceptions import ItineraryGenerationError
from backend.core.logging import get_logger
from backend.models.request import TouristProfile
from backend.models.response import ItineraryResponse

logger = get_logger(__name__)
router = APIRouter()


@router.post(
    "/api/itinerary/generate",
    response_model=ItineraryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def generate_itinerary(
    profile: TouristProfile,
    itinerary_engine = None,
) -> ItineraryResponse:
    """Generate a personalized itinerary.
    
    Args:
        profile: TouristProfile with user preferences
        itinerary_engine: Injected itinerary engine
        
    Returns:
        ItineraryResponse with day-by-day plan
        
    Raises:
        HTTPException: If generation fails
    """
    try:
        if not itinerary_engine:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Itinerary engine not initialized",
            )
        
        logger.info(
            "Generating itinerary",
            duration_days=profile.duration_days,
            interests_count=len(profile.interests),
            eco_priority=profile.eco_priority,
        )
        
        # Generate itinerary
        itinerary = itinerary_engine.generate(profile)
        
        logger.info(
            "Itinerary generated successfully",
            duration_days=itinerary.duration_days,
            eco_score=itinerary.eco_score_average,
        )
        
        return itinerary
        
    except ItineraryGenerationError as e:
        logger.error("Itinerary generation error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Itinerary endpoint error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate itinerary",
        )
