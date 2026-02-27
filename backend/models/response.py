"""Response schemas for API endpoints."""
from pydantic import BaseModel, Field


class Source(BaseModel):
    """Citation source for RAG response."""

    file: str = Field(..., description="Source markdown file name")
    destination: str | None = Field(default=None, description="Destination name")
    excerpt: str = Field(..., description="Relevant excerpt from source")


class ChatResponse(BaseModel):
    """Response from chat endpoint."""

    answer: str = Field(..., description="AI-generated answer")
    sources: list[Source] = Field(default_factory=list, description="Source citations")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    suggested_destinations: list[str] = Field(
        default_factory=list, description="Suggested destinations based on query"
    )
    eco_tip: str | None = Field(default=None, description="Relevant eco-friendly tip")
    session_id: str = Field(..., description="Session identifier for conversation tracking")


class DestinationSummary(BaseModel):
    """Concise destination summary."""

    id: str = Field(..., description="Destination ID")
    name: str = Field(..., description="Destination name")
    region: str = Field(..., description="Region in Tunisia")
    eco_score: float = Field(..., ge=1, le=10, description="Eco-friendliness score")
    category_tags: list[str] = Field(default_factory=list, description="Cultural categories")
    highlights: list[str] = Field(default_factory=list, description="Key highlights")


class DestinationDetail(BaseModel):
    """Full destination details."""

    id: str = Field(..., description="Destination ID")
    name: str = Field(..., description="Destination name")
    region: str = Field(..., description="Region in Tunisia")
    description: str = Field(..., description="Detailed description")
    eco_score: float = Field(..., ge=1, le=10)
    crowd_density: str = Field(..., pattern="^(low|medium|high)$")
    best_months: list[str] = Field(default_factory=list)
    avoid_months: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    practical_info: dict = Field(
        default_factory=dict,
        description="Hours, entry fees, accessibility info",
    )
    is_unesco: bool = Field(default=False, description="UNESCO World Heritage Site")


class DestinationListResponse(BaseModel):
    """Response for destination listing."""

    total_destinations: int = Field(..., description="Total number of destinations")
    destinations: list[DestinationSummary] = Field(
        default_factory=list, description="List of destination summaries"
    )


class EcoScoreResponse(BaseModel):
    """Detailed eco-score breakdown for a destination."""

    destination: str = Field(..., description="Destination name")
    overall_score: float = Field(..., ge=1, le=10, description="Overall eco score")
    crowd_density: str = Field(..., pattern="^(low|medium|high)$")
    sustainability_rating: str = Field(..., pattern="^(poor|fair|good|excellent)$")
    best_months: list[str] = Field(default_factory=list, description="Best visiting months")
    avoid_months: list[str] = Field(default_factory=list, description="Months to avoid")
    eco_tips: list[str] = Field(default_factory=list, description="Eco-friendly recommendations")
    score_breakdown: dict = Field(
        default_factory=dict,
        description="Breakdown of score factors",
    )


class ItineraryStop(BaseModel):
    """Single stop in an itinerary."""

    name: str = Field(..., description="Destination or activity name")
    duration_hours: float = Field(..., ge=0.5, description="Duration in hours")
    eco_score: float = Field(..., ge=1, le=10, description="Eco-friendliness score")
    category: str = Field(
        ...,
        pattern="^(heritage|nature|beach|food|culture|adventure|wellness|photography)$",
    )
    description: str = Field(..., description="Activity or location description")
    tips: list[str] = Field(default_factory=list, description="Practical tips")
    transport_to_next: str = Field(default="", description="How to get to next stop")


class ItineraryDay(BaseModel):
    """Single day in an itinerary."""

    day_number: int = Field(..., ge=1, description="Day number")
    title: str = Field(..., description="Day title")
    stops: list[ItineraryStop] = Field(default_factory=list, description="Daily stops")
    accommodation_suggestion: str = Field(
        default="", description="Recommended accommodation"
    )
    daily_budget_estimate: str = Field(
        default="", description="Estimated daily budget"
    )


class ItineraryResponse(BaseModel):
    """Complete itinerary response."""

    title: str = Field(..., description="Itinerary title")
    duration_days: int = Field(..., ge=1, description="Total duration")
    total_budget_estimate: str = Field(..., description="Total estimated budget")
    eco_score_average: float = Field(..., ge=1, le=10, description="Average eco score")
    days: list[ItineraryDay] = Field(default_factory=list, description="Daily itineraries")
    packing_tips: list[str] = Field(default_factory=list, description="What to pack")
    best_season: str = Field(..., description="Recommended season")
    sustainability_notes: list[str] = Field(
        default_factory=list, description="Sustainability tips"
    )


class HealthCheckResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., pattern="^(healthy|degraded|unhealthy)$")
    vectorstore_loaded: bool = Field(..., description="Vector store availability")
    destinations_indexed: int = Field(..., ge=0, description="Number of indexed destinations")
    model: str = Field(..., description="LLM model in use")
    uptime_seconds: float = Field(..., ge=0, description="Uptime in seconds")
