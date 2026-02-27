"""Google Maps integration service."""
import googlemaps

from backend.core.config import settings
from backend.core.exceptions import MapsServiceError
from backend.core.logging import LoggerMixin


class MapsService(LoggerMixin):
    """Handles Google Maps API interactions."""

    def __init__(self) -> None:
        """Initialize maps service."""
        super().__init__()
        try:
            self.client = googlemaps.Client(key=settings.google_maps_api_key)
            self.log_info("Google Maps client initialized")
        except Exception as e:
            self.log_error("Failed to initialize Google Maps client", error=str(e))
            self.client = None

    def get_distance(self, origin: str, destination: str) -> dict | None:
        """Get distance between two locations.

        Args:
            origin: Starting location
            destination: Ending location

        Returns:
            Distance info dict or None if request fails
        """
        try:
            if not self.client:
                self.log_warning("Maps client not initialized")
                return None

            result = self.client.distance_matrix(origin, destination)

            if result["status"] == "OK":
                element = result["rows"][0]["elements"][0]

                if element["status"] == "OK":
                    return {
                        "distance_meters": element["distance"]["value"],
                        "distance_text": element["distance"]["text"],
                        "duration_seconds": element["duration"]["value"],
                        "duration_text": element["duration"]["text"],
                    }

            self.log_warning("Distance matrix request unsuccessful", status=result["status"])
            return None

        except Exception as e:
            self.log_error("Distance calculation failed", error=str(e))
            raise MapsServiceError(f"Distance calculation failed: {str(e)}")

    def get_place_details(self, place_name: str) -> dict | None:
        """Get coordinates and details for a place.

        Args:
            place_name: Name of the place

        Returns:
            Place details dict or None if request fails
        """
        try:
            if not self.client:
                self.log_warning("Maps client not initialized")
                return None

            geocode_result = self.client.geocode(place_name)

            if geocode_result:
                location = geocode_result[0]

                return {
                    "name": location.get("formatted_address", place_name),
                    "lat": location["geometry"]["location"]["lat"],
                    "lng": location["geometry"]["location"]["lng"],
                    "place_id": location.get("place_id", ""),
                }

            self.log_warning("Place not found", place=place_name)
            return None

        except Exception as e:
            self.log_error("Place details request failed", place=place_name, error=str(e))
            raise MapsServiceError(f"Place details request failed: {str(e)}")

    def search_nearby(self, location: tuple, place_type: str, radius: int = 1000) -> list[dict]:
        """Search for nearby places.

        Args:
            location: Tuple of (latitude, longitude)
            place_type: Type of place to search for
            radius: Search radius in meters

        Returns:
            List of nearby places
        """
        try:
            if not self.client:
                self.log_warning("Maps client not initialized")
                return []

            result = self.client.places_nearby(
                location=location,
                type=place_type,
                radius=radius,
            )

            places = []

            if result["status"] == "OK":
                for place in result.get("results", []):
                    places.append(
                        {
                            "name": place.get("name", ""),
                            "lat": place["geometry"]["location"]["lat"],
                            "lng": place["geometry"]["location"]["lng"],
                            "rating": place.get("rating", None),
                            "types": place.get("types", []),
                        }
                    )

            self.log_info(
                "Nearby places search completed",
                place_type=place_type,
                results_count=len(places),
            )

            return places

        except Exception as e:
            self.log_error("Nearby places search failed", error=str(e))
            raise MapsServiceError(f"Nearby places search failed: {str(e)}")

    def is_available(self) -> bool:
        """Check if Maps service is available.

        Returns:
            True if client is initialized
        """
        return self.client is not None
