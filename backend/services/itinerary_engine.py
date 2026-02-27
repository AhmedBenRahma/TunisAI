"""AI-powered itinerary generation engine."""
import json

from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from backend.core.config import settings
from backend.core.exceptions import ItineraryGenerationError
from backend.core.logging import LoggerMixin
from backend.models.request import TouristProfile
from backend.models.response import (
    ItineraryDay,
    ItineraryResponse,
    ItineraryStop,
)
from backend.services.eco_scorer import EcoScorer
from backend.services.vector_store import VectorStoreManager


class ItineraryEngine(LoggerMixin):
    """Generates personalized travel itineraries based on tourist profiles."""

    def __init__(
        self, vectorstore_manager: VectorStoreManager, eco_scorer: EcoScorer
    ) -> None:
        """Initialize itinerary engine.

        Args:
            vectorstore_manager: Vector store manager instance
            eco_scorer: Eco scoring service
        """
        super().__init__()
        self.vectorstore_manager = vectorstore_manager
        self.eco_scorer = eco_scorer
        self.llm = ChatOpenAI(
            model=settings.model_name,
            api_key=settings.openai_api_key,
            temperature=0.8,
        )

    def generate(self, profile: TouristProfile) -> ItineraryResponse:
        """Generate a personalized itinerary.

        Args:
            profile: TouristProfile with user preferences

        Returns:
            ItineraryResponse with day-by-day plan

        Raises:
            ItineraryGenerationError: If generation fails
        """
        try:
            self.log_info(
                "Generating itinerary",
                duration=profile.duration_days,
                interests=profile.interests,
                eco_priority=profile.eco_priority,
            )

            # Retrieve relevant destination information
            query = self._build_retrieval_query(profile)
            retrieved_docs = self.vectorstore_manager.search_with_score(
                query, k=10
            )

            if not retrieved_docs:
                raise ItineraryGenerationError(
                    "No relevant destinations found for profile"
                )

            # Prepare context
            context = self._prepare_itinerary_context(retrieved_docs)

            # Build prompt for itinerary generation
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """You are an expert Tunisia travel planner creating detailed, personalized itineraries.
Generate a practical, day-by-day itinerary as a JSON object.
Include realistic timings, eco-friendly suggestions, and practical tips.
Format as valid JSON matching this structure:
{{
  "title": "Itinerary Title",
  "duration_days": <int>,
  "total_budget_estimate": "<budget_string>",
  "eco_score_average": <float 1-10>,
  "days": [
    {{
      "day_number": <int>,
      "title": "Day Title",
      "stops": [
        {{
          "name": "Place Name",
          "duration_hours": <float>,
          "eco_score": <float 1-10>,
          "category": "heritage|nature|beach|food|culture|adventure|wellness|photography",
          "description": "Description",
          "tips": ["tip1", "tip2"],
          "transport_to_next": "How to get to next location"
        }}
      ],
      "accommodation_suggestion": "Suggested hotel/riad",
      "daily_budget_estimate": "Budget estimate"
    }}
  ],
  "packing_tips": ["tip1", "tip2"],
  "best_season": "Recommended season",
  "sustainability_notes": ["note1", "note2"]
}}""",
                    ),
                    (
                        "human",
                        """Create a {duration} day itinerary for a tourist with these preferences:
Interests: {interests}
Budget: {budget}
Eco Priority: {eco_priority}
Mobility: {mobility}
Starting City: {start_city}
Languages: {languages}

Available destination information:
{context}

Generate a practical, detailed itinerary as JSON.""",
                    ),
                ]
            )

            # Generate itinerary
            chain = prompt | self.llm

            response = chain.invoke(
                {
                    "duration": profile.duration_days,
                    "interests": ", ".join(profile.interests),
                    "budget": profile.budget,
                    "eco_priority": profile.eco_priority,
                    "mobility": profile.mobility,
                    "start_city": profile.start_city,
                    "languages": ", ".join(profile.languages),
                    "context": context,
                }
            )

            # Parse response
            itinerary_data = self._parse_itinerary_response(response.content)

            # Enhance with eco scores if enabled
            if profile.eco_priority:
                itinerary_data = self._enhance_with_eco_scores(itinerary_data)

            # Convert to response object
            itinerary_response = self._build_response(itinerary_data)

            self.log_info(
                "Itinerary generated successfully",
                days=itinerary_response.duration_days,
                eco_avg=itinerary_response.eco_score_average,
            )

            return itinerary_response

        except ItineraryGenerationError:
            raise
        except Exception as e:
            self.log_error("Itinerary generation failed", error=str(e))
            raise ItineraryGenerationError(f"Generation failed: {str(e)}")

    def _build_retrieval_query(self, profile: TouristProfile) -> str:
        """Build retrieval query from tourist profile.

        Args:
            profile: TouristProfile

        Returns:
            Query string for vector store
        """
        query_parts = []

        for interest in profile.interests:
            query_parts.append(interest)

        if profile.eco_priority:
            query_parts.append("eco-friendly sustainable")

        query_parts.append("Tunisia destinations")

        return " ".join(query_parts)

    def _prepare_itinerary_context(self, retrieved_docs: list[tuple]) -> str:
        """Prepare context from retrieved documents.

        Args:
            retrieved_docs: List of (document, score) tuples

        Returns:
            Formatted context text
        """
        context_parts = []

        for doc, score in retrieved_docs:
            destination = doc.metadata.get("destination_name", "Unknown")
            category = doc.metadata.get("category", "general")

            context_parts.append(
                f"\n## {destination} ({category})\n{doc.page_content}"
            )

        return "\n".join(context_parts)

    def _parse_itinerary_response(self, response_text: str) -> dict:
        """Parse JSON itinerary from LLM response.

        Args:
            response_text: LLM response text

        Returns:
            Parsed itinerary dictionary

        Raises:
            ItineraryGenerationError: If parsing fails
        """
        try:
            # Extract JSON from response
            json_match = response_text.find("{")
            if json_match == -1:
                raise ValueError("No JSON found in response")

            json_str = response_text[json_match:]
            json_end = json_str.rfind("}") + 1
            json_str = json_str[:json_end]

            return json.loads(json_str)

        except Exception as e:
            self.log_error("Failed to parse itinerary JSON", error=str(e))
            raise ItineraryGenerationError(f"JSON parsing failed: {str(e)}")

    def _enhance_with_eco_scores(self, itinerary_data: dict) -> dict:
        """Enhance itinerary with eco scores.

        Args:
            itinerary_data: Parsed itinerary data

        Returns:
            Enhanced itinerary with eco scores
        """
        try:
            for day in itinerary_data.get("days", []):
                for stop in day.get("stops", []):
                    destination_name = stop.get("name", "")

                    # Try to get eco score
                    try:
                        eco_response = self.eco_scorer.score(destination_name)
                        stop["eco_score"] = eco_response.overall_score
                    except Exception:
                        # Keep original eco score if scoring fails
                        pass

            return itinerary_data

        except Exception as e:
            self.log_warning("Failed to enhance with eco scores", error=str(e))
            return itinerary_data

    def _build_response(self, itinerary_data: dict) -> ItineraryResponse:
        """Build ItineraryResponse from parsed data.

        Args:
            itinerary_data: Parsed itinerary dictionary

        Returns:
            ItineraryResponse object
        """
        days = []

        for day_data in itinerary_data.get("days", []):
            stops = []

            for stop_data in day_data.get("stops", []):
                stop = ItineraryStop(
                    name=stop_data.get("name", ""),
                    duration_hours=stop_data.get("duration_hours", 1.0),
                    eco_score=stop_data.get("eco_score", 7.0),
                    category=stop_data.get("category", "culture"),
                    description=stop_data.get("description", ""),
                    tips=stop_data.get("tips", []),
                    transport_to_next=stop_data.get("transport_to_next", ""),
                )
                stops.append(stop)

            day = ItineraryDay(
                day_number=day_data.get("day_number", 1),
                title=day_data.get("title", f"Day {day_data.get('day_number', 1)}"),
                stops=stops,
                accommodation_suggestion=day_data.get("accommodation_suggestion", ""),
                daily_budget_estimate=day_data.get("daily_budget_estimate", ""),
            )
            days.append(day)

        # Calculate average eco score
        all_eco_scores = []
        for day in days:
            for stop in day.stops:
                all_eco_scores.append(stop.eco_score)

        avg_eco_score = (
            sum(all_eco_scores) / len(all_eco_scores) if all_eco_scores else 7.0
        )

        return ItineraryResponse(
            title=itinerary_data.get("title", "Tunisia Itinerary"),
            duration_days=itinerary_data.get("duration_days", 1),
            total_budget_estimate=itinerary_data.get("total_budget_estimate", ""),
            eco_score_average=round(avg_eco_score, 1),
            days=days,
            packing_tips=itinerary_data.get("packing_tips", []),
            best_season=itinerary_data.get("best_season", ""),
            sustainability_notes=itinerary_data.get("sustainability_notes", []),
        )
