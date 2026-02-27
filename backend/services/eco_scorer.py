"""Eco-scoring service for destinations."""
import json

from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from backend.core.config import settings
from backend.core.exceptions import EcoScoringError
from backend.core.logging import LoggerMixin
from backend.models.response import EcoScoreResponse
from backend.services.vector_store import VectorStoreManager


class EcoScorer(LoggerMixin):
    """Calculates eco-friendliness scores for destinations."""

    def __init__(self, vectorstore_manager: VectorStoreManager) -> None:
        """Initialize eco scorer.

        Args:
            vectorstore_manager: Vector store manager instance
        """
        super().__init__()
        self.vectorstore_manager = vectorstore_manager
        self.llm = ChatOpenAI(
            model=settings.model_name,
            api_key=settings.openai_api_key,
            temperature=0.6,
        )

    def score(self, destination: str) -> EcoScoreResponse:
        """Calculate eco-score for a destination.

        Args:
            destination: Destination name

        Returns:
            EcoScoreResponse with detailed breakdown

        Raises:
            EcoScoringError: If scoring fails
        """
        try:
            self.log_info("Calculating eco score", destination=destination)

            # Retrieve destination information
            retrieved_docs = self.vectorstore_manager.search_with_score(
                f"eco {destination} sustainability", k=5
            )

            if not retrieved_docs:
                self.log_warning("No eco data found for destination", destination=destination)
                return self._default_eco_score(destination)

            # Prepare context
            context = "\n".join(
                [doc.page_content for doc, score in retrieved_docs]
            )

            # Build prompt
            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """You are an eco-tourism expert. Analyze the provided information about a destination 
and return a JSON object with an eco-score (1-10), crowd density, sustainability rating, and tips.
Return valid JSON matching this structure:
{
  "overall_score": <number 1-10>,
  "crowd_density": "low|medium|high",
  "sustainability_rating": "poor|fair|good|excellent",
  "best_months": ["month1", "month2"],
  "avoid_months": ["month1", "month2"],
  "eco_tips": ["tip1", "tip2", "tip3"],
  "score_breakdown": {
    "conservation_status": <1-10>,
    "crowd_management": <1-10>,
    "local_economy_impact": <1-10>,
    "infrastructure_sustainability": <1-10>,
    "carbon_footprint": <1-10>
  }
}""",
                    ),
                    (
                        "human",
                        """Analyze the eco-friendliness of {destination}:

{context}

Provide eco-score as JSON.""",
                    ),
                ]
            )

            # Generate score
            chain = prompt | self.llm
            response = chain.invoke(
                {"destination": destination, "context": context}
            )

            # Parse response
            score_data = self._parse_score_response(response.content)

            # Build response
            eco_response = EcoScoreResponse(
                destination=destination,
                overall_score=score_data.get("overall_score", 7.0),
                crowd_density=score_data.get("crowd_density", "medium"),
                sustainability_rating=score_data.get("sustainability_rating", "good"),
                best_months=score_data.get("best_months", []),
                avoid_months=score_data.get("avoid_months", []),
                eco_tips=score_data.get("eco_tips", []),
                score_breakdown=score_data.get("score_breakdown", {}),
            )

            self.log_info(
                "Eco score calculated",
                destination=destination,
                score=eco_response.overall_score,
            )

            return eco_response

        except Exception as e:
            self.log_error("Eco scoring failed", destination=destination, error=str(e))
            raise EcoScoringError(f"Eco scoring failed: {str(e)}")

    def _parse_score_response(self, response_text: str) -> dict:
        """Parse JSON score from LLM response.

        Args:
            response_text: LLM response text

        Returns:
            Parsed score dictionary
        """
        try:
            json_match = response_text.find("{")
            if json_match == -1:
                raise ValueError("No JSON found in response")

            json_str = response_text[json_match:]
            json_end = json_str.rfind("}") + 1
            json_str = json_str[:json_end]

            return json.loads(json_str)

        except Exception as e:
            self.log_warning("Failed to parse eco score JSON", error=str(e))
            return self._default_score_dict()

    def _default_eco_score(self, destination: str) -> EcoScoreResponse:
        """Return default eco-score when data unavailable.

        Args:
            destination: Destination name

        Returns:
            Default EcoScoreResponse
        """
        return EcoScoreResponse(
            destination=destination,
            overall_score=7.0,
            crowd_density="medium",
            sustainability_rating="good",
            best_months=["April", "May", "September", "October"],
            avoid_months=["August"],
            eco_tips=[
                "Visit during shoulder seasons to reduce impact",
                "Support local businesses and guides",
                "Follow Leave No Trace principles",
            ],
            score_breakdown={},
        )

    def _default_score_dict(self) -> dict:
        """Return default score dictionary.

        Returns:
            Default score data
        """
        return {
            "overall_score": 7.0,
            "crowd_density": "medium",
            "sustainability_rating": "good",
            "best_months": ["April", "May", "September", "October"],
            "avoid_months": ["August"],
            "eco_tips": [
                "Visit during shoulder seasons",
                "Support local businesses",
                "Follow Leave No Trace principles",
            ],
            "score_breakdown": {
                "conservation_status": 7,
                "crowd_management": 6,
                "local_economy_impact": 7,
                "infrastructure_sustainability": 7,
                "carbon_footprint": 7,
            },
        }
