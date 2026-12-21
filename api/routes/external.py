from fastapi import APIRouter, Depends, HTTPException, Query, status

from api.dependencies import (
    get_currency_service,
    get_current_user,
    get_weather_service,
)
from api.schemas.external import ExchangeRateResponse, WeatherResponse
from models.accounts.user import User
from services.currency_service import CurrencyService
from services.weather_service import WeatherService
from utils.input_validator import InputValidator

router = APIRouter(tags=["external services"])


@router.get("/weather", response_model=WeatherResponse)
def get_weather(
    city: str = Query(min_length=2, max_length=60),
    current_user: User = Depends(get_current_user),
    weather_service: WeatherService = Depends(get_weather_service),
) -> WeatherResponse:
    try:
        clean_city = InputValidator.validate_city_name(city)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    try:
        result = weather_service.get_project_weather(current_user, clean_city)
    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu rol no permite consultar el clima.",
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró la ciudad solicitada.",
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="El proveedor climático no pudo completar la consulta.",
        ) from error
    return WeatherResponse(**result)


@router.get("/currency/rates", response_model=ExchangeRateResponse)
def get_exchange_rate(
    base_currency: str = Query(min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    target_currency: str = Query(min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    current_user: User = Depends(get_current_user),
    currency_service: CurrencyService = Depends(get_currency_service),
) -> ExchangeRateResponse:
    try:
        rate = currency_service.get_exchange_rate(
            current_user,
            base_currency,
            target_currency,
        )
    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu rol no permite consultar tipos de cambio.",
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el tipo de cambio solicitado.",
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="El proveedor de tipos de cambio no pudo completar la consulta.",
        ) from error

    return ExchangeRateResponse(
        base_currency=base_currency.strip().upper(),
        target_currency=target_currency.strip().upper(),
        exchange_rate=rate,
    )
