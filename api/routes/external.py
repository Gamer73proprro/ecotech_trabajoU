from fastapi import APIRouter, Depends, Query

from api.dependencies import get_current_user, get_external_service
from api.schemas.external import ExchangeRateResponse, WeatherResponse
from api.services.external_service import ExternalService
from models.accounts.user import User

router = APIRouter(tags=["external services"])


@router.get("/weather", response_model=WeatherResponse)
def get_weather(
    city: str = Query(min_length=2, max_length=60),
    current_user: User = Depends(get_current_user),
    external_service: ExternalService = Depends(get_external_service),
) -> WeatherResponse:
    weather = external_service.get_weather(current_user, city)
    return WeatherResponse(**weather)


@router.get("/currency/rates", response_model=ExchangeRateResponse)
def get_exchange_rate(
    base_currency: str = Query(min_length=3, max_length=3),
    target_currency: str = Query(min_length=3, max_length=3),
    current_user: User = Depends(get_current_user),
    external_service: ExternalService = Depends(get_external_service),
) -> ExchangeRateResponse:
    exchange_rate = external_service.get_exchange_rate(
        current_user,
        base_currency,
        target_currency,
    )
    return ExchangeRateResponse(**exchange_rate)
