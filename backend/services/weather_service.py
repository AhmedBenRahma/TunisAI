"""OpenWeatherMap integration service."""
import requests

from backend.core.config import settings
from backend.core.exceptions import WeatherServiceError
from backend.core.logging import LoggerMixin


class WeatherService(LoggerMixin):
    """Handles OpenWeatherMap API interactions."""

    BASE_URL = "https://api.openweathermap.org/data/2.5"

    def __init__(self) -> None:
        """Initialize weather service."""
        super().__init__()
        self.api_key = settings.openweather_api_key
        self.log_info("Weather service initialized")

    def get_current_weather(self, city: str) -> dict | None:
        """Get current weather for a city.

        Args:
            city: City name

        Returns:
            Weather data dict or None if request fails
        """
        try:
            url = f"{self.BASE_URL}/weather"
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric",
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            return {
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "weather": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "wind_speed": data["wind"]["speed"],
                "cloudiness": data["clouds"]["all"],
                "sunrise": data["sys"]["sunrise"],
                "sunset": data["sys"]["sunset"],
            }

        except requests.RequestException as e:
            self.log_warning("Weather request failed", city=city, error=str(e))
            return None
        except Exception as e:
            self.log_error("Weather parsing failed", error=str(e))
            raise WeatherServiceError(f"Weather request failed: {str(e)}")

    def get_forecast(self, city: str, days: int = 5) -> dict | None:
        """Get weather forecast for a city.

        Args:
            city: City name
            days: Number of days to forecast (max 5)

        Returns:
            Forecast data dict or None if request fails
        """
        try:
            url = f"{self.BASE_URL}/forecast"
            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric",
                "cnt": min(days * 8, 40),  # 5-day forecast, 8 forecasts per day
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            forecasts = []

            for item in data["list"]:
                forecasts.append(
                    {
                        "datetime": item["dt"],
                        "temperature": item["main"]["temp"],
                        "feels_like": item["main"]["feels_like"],
                        "humidity": item["main"]["humidity"],
                        "weather": item["weather"][0]["main"],
                        "description": item["weather"][0]["description"],
                        "wind_speed": item["wind"]["speed"],
                        "rainfall": item.get("rain", {}).get("3h", 0),
                    }
                )

            return {
                "city": data["city"]["name"],
                "country": data["city"]["country"],
                "forecasts": forecasts,
            }

        except requests.RequestException as e:
            self.log_warning("Forecast request failed", city=city, error=str(e))
            return None
        except Exception as e:
            self.log_error("Forecast parsing failed", error=str(e))
            raise WeatherServiceError(f"Forecast request failed: {str(e)}")

    def get_air_quality(self, latitude: float, longitude: float) -> dict | None:
        """Get air quality data for a location.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Air quality data dict or None if request fails
        """
        try:
            url = f"{self.BASE_URL}/air_pollution"
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.api_key,
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if not data["list"]:
                return None

            air_data = data["list"][0]

            return {
                "aqi": air_data["main"]["aqi"],
                "components": air_data.get("components", {}),
            }

        except requests.RequestException as e:
            self.log_warning(
                "Air quality request failed",
                lat=latitude,
                lon=longitude,
                error=str(e),
            )
            return None
        except Exception as e:
            self.log_error("Air quality parsing failed", error=str(e))
            raise WeatherServiceError(f"Air quality request failed: {str(e)}")

    def get_best_visiting_season(self, city: str) -> str:
        """Get best visiting season for a city based on climate.

        Args:
            city: City name

        Returns:
            Best visiting season description
        """
        # Tunisia-specific behavior
        if city.lower() in ["sahara", "douz", "tozeur", "desert"]:
            return "November - March (coolest desert temperatures)"

        return "April - May, September - October (mild temperatures, less crowded)"
