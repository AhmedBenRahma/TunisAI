"""Request schemas for API endpoints."""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Schema for chat endpoint request."""

    message: str = Field(..., min_length=1, max_length=1000)
    session_id: str = Field(default="default_session")
    language: str = Field(default="en", pattern="^[a-z]{2}$")

    class Config:
        """Example for documentation."""

        json_schema_extra = {
            "example": {
                "message": "What are the best eco-friendly destinations in Tunisia?",
                "session_id": "user_123",
                "language": "en",
            }
        }


class TouristProfile(BaseModel):
    """Schema for tourist profile to generate itineraries."""

    interests: list[str] = Field(
        ...,
        min_items=1,
        description="List of interests: history, beach, food, adventure, nature, culture, photography, wellness",
    )
    budget: str = Field(
        ...,
        pattern="^(budget|mid-range|luxury)$",
        description="Budget category",
    )
    duration_days: int = Field(..., ge=1, le=30, description="Trip duration in days")
    eco_priority: bool = Field(default=True, description="Prioritize eco-friendly recommendations")
    mobility: str = Field(default="full", pattern="^(full|limited|wheelchair)$")
    languages: list[str] = Field(default=["en"], min_items=1)
    start_city: str = Field(default="Tunis", description="Starting city for the itinerary")

    class Config:
        """Example for documentation."""

        json_schema_extra = {
            "example": {
                "interests": ["history", "beach"],
                "budget": "mid-range",
                "duration_days": 7,
                "eco_priority": True,
                "mobility": "full",
                "languages": ["en"],
                "start_city": "Tunis",
            }
        }
