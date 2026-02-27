"""Custom exception classes for TunisAI."""


class TunisAIException(Exception):
    """Base exception for all TunisAI errors."""

    pass


class ConfigurationError(TunisAIException):
    """Raised when configuration is invalid or missing."""

    pass


class VectorStoreError(TunisAIException):
    """Raised when vector store operations fail."""

    pass


class RAGPipelineError(TunisAIException):
    """Raised when RAG pipeline fails."""

    pass


class IngestionError(TunisAIException):
    """Raised when knowledge base ingestion fails."""

    pass


class ItineraryGenerationError(TunisAIException):
    """Raised when itinerary generation fails."""

    pass


class EcoScoringError(TunisAIException):
    """Raised when eco scoring fails."""

    pass


class MapsServiceError(TunisAIException):
    """Raised when maps service fails."""

    pass


class WeatherServiceError(TunisAIException):
    """Raised when weather service fails."""

    pass


class DestinationNotFoundError(TunisAIException):
    """Raised when a destination is not found."""

    pass
