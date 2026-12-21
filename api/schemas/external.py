from pydantic import BaseModel


class WeatherResponse(BaseModel):
    city: str
    temperature_c: float
    humidity_percent: int
    condition: str
    operationally_viable: bool
    recommendation: str


class ExchangeRateResponse(BaseModel):
    base_currency: str
    target_currency: str
    exchange_rate: float
