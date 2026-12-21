import os
from typing import Any

import requests
from dotenv import load_dotenv

from models.accounts.user import User
from utils.input_validator import InputValidator

load_dotenv()


class WeatherService:
    """Consumes external weather API safely to support EcoTech project planning."""

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(self, timeout: int = 5):
        self.__api_key = os.getenv("WEATHER_API_KEY", "").strip()
        self.__timeout = timeout

    def get_project_weather(self, current_user: User, city: str) -> dict[str, Any]:
        if current_user is None or current_user.is_enabled() is False:
            raise PermissionError("Active authenticated session is required to consume external APIs.")
        if not current_user.get_role().have_permission("weather_query"):
            raise PermissionError("User role is not authorized to access weather services.")

        clean_city = InputValidator.validate_city_name(city)

        if not self.__api_key:
            raise RuntimeError("Weather service configuration is incomplete. Contact the administrator.")

        params = {
            "q": clean_city,
            "appid": self.__api_key,
            "units": "metric",
            "lang": "en"
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=self.__timeout)
        except requests.exceptions.Timeout as exc:
            raise RuntimeError("The weather service took too long to respond. Please try again later.") from exc
        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError("Unable to connect to the external weather service. Check network access.") from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError("An unexpected network error occurred while querying the weather service.") from exc

        if response.status_code == 401:
            raise RuntimeError("External weather service authentication failed.")
        if response.status_code == 404:
            raise ValueError(f"City '{clean_city}' was not found by the weather service.")
        if response.status_code >= 500:
            raise RuntimeError("The external weather provider is currently experiencing server issues.")
        if response.status_code != 200:
            raise RuntimeError(f"Unexpected HTTP status ({response.status_code}) from weather service.")

        try:
            payload = response.json()
            temperature = float(payload["main"]["temp"])
            humidity = int(payload["main"]["humidity"])
            condition = str(payload["weather"][0]["description"])
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Received malformed data from the weather service.") from exc

        is_viable = (5.0 <= temperature <= 35.0) and (humidity < 85)
        if is_viable:
            recommendation = "Optimal conditions for outdoor project operations."
        else:
            recommendation = "Warning: Adverse weather detected. Consider rescheduling field activities."

        return {
            "city": clean_city,
            "temperature_c": temperature,
            "humidity_percent": humidity,
            "condition": condition,
            "operationally_viable": is_viable,
            "recommendation": recommendation
        }