from api.services.errors import (
    ExternalServiceError,
    ForbiddenError,
    InvalidOperationError,
    NotFoundError,
)
from models.accounts.user import User
from services.currency_service import CurrencyService
from services.weather_service import WeatherService
from utils.input_validator import InputValidator


class ExternalService:
    def __init__(
        self,
        weather_service: WeatherService,
        currency_service: CurrencyService,
    ):
        self.weather_service = weather_service
        self.currency_service = currency_service

    def get_weather(self, current_user: User, city: str) -> dict:
        try:
            clean_city = InputValidator.validate_city_name(city)
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        try:
            return self.weather_service.get_project_weather(current_user, clean_city)
        except PermissionError as error:
            raise ForbiddenError(
                "Tu rol no permite consultar el clima."
            ) from error
        except ValueError as error:
            raise NotFoundError("No se encontró la ciudad solicitada.") from error
        except RuntimeError as error:
            raise ExternalServiceError(
                "El proveedor climático no pudo completar la consulta."
            ) from error

    def get_exchange_rate(
        self,
        current_user: User,
        base_currency: str,
        target_currency: str,
    ) -> dict:
        try:
            clean_base = InputValidator.validate_currency_code(base_currency)
            clean_target = InputValidator.validate_currency_code(target_currency)
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        try:
            rate = self.currency_service.get_exchange_rate(
                current_user,
                clean_base,
                clean_target,
            )
        except PermissionError as error:
            raise ForbiddenError(
                "Tu rol no permite consultar tipos de cambio."
            ) from error
        except ValueError as error:
            raise NotFoundError(
                "No se encontró el tipo de cambio solicitado."
            ) from error
        except RuntimeError as error:
            raise ExternalServiceError(
                "El proveedor de tipos de cambio no pudo completar la consulta."
            ) from error

        return {
            "base_currency": clean_base,
            "target_currency": clean_target,
            "exchange_rate": rate,
        }
