"""Models package initialization."""
from backend.models.request import ChatRequest, TouristProfile
from backend.models.response import (
    ChatResponse,
    DestinationDetail,
    DestinationListResponse,
    DestinationSummary,
    EcoScoreResponse,
    HealthCheckResponse,
    ItineraryDay,
    ItineraryResponse,
    ItineraryStop,
    Source,
)

__all__ = [
    "ChatRequest",
    "TouristProfile",
    "ChatResponse",
    "Source",
    "DestinationSummary",
    "DestinationDetail",
    "DestinationListResponse",
    "EcoScoreResponse",
    "ItineraryStop",
    "ItineraryDay",
    "ItineraryResponse",
    "HealthCheckResponse",
]
