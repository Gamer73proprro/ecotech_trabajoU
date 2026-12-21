import os
from typing import Any

import requests
from dotenv import load_dotenv

from models.accounts.user import User
from security.encryptions.aes_encryption import AESEncryption
from models.staff.employee import Employee
from utils.input_validator import InputValidator

load_dotenv()


class CurrencyService:
    """Consumes external exchange-rate API safely for international employee payments."""

    BASE_URL = "https://v6.exchangerate-api.com/v6"

    def __init__(self, timeout: int = 5):
        self.__api_key = os.getenv("EXCHANGE_API_KEY", "").strip()
        self.__timeout = timeout

    def get_exchange_rate(
        self,
        current_user: User,
        base_currency: str,
        target_currency: str
    ) -> float:
        # 1. Session and role permission validation
        if current_user is None or current_user.is_enabled() is False:
            raise PermissionError("Active authenticated session is required to consume external APIs.")
        if not current_user.get_role().have_permission("currency_exchange"):
            raise PermissionError("User role is not authorized to access currency exchange services.")

        # 2. Input sanitization
        clean_base = InputValidator.validate_currency_code(base_currency)
        clean_target = InputValidator.validate_currency_code(target_currency)

        if not self.__api_key:
            raise RuntimeError("Currency service configuration is incomplete. Contact the administrator.")

        url = f"{self.BASE_URL}/{self.__api_key}/latest/{clean_base}"

        # 3. HTTP request with timeout and network error control
        try:
            response = requests.get(url, timeout=self.__timeout)
        except requests.exceptions.Timeout as exc:
            raise RuntimeError("The exchange-rate service timed out. Please try again later.") from exc
        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError("Unable to connect to the exchange-rate service. Check network access.") from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError("A network error occurred while querying exchange rates.") from exc

        # 4. Safe HTTP status code handling (never expose the URL containing self.__api_key)
        if response.status_code in (401, 403):
            raise RuntimeError("External exchange-rate service authentication failed.")
        if response.status_code == 404:
            raise ValueError(f"Base currency '{clean_base}' is not supported.")
        if response.status_code >= 500:
            raise RuntimeError("The external exchange-rate provider is experiencing server issues.")
        if response.status_code != 200:
            raise RuntimeError(f"Unexpected HTTP status ({response.status_code}) from currency service.")

        # 5. Extract and verify target rate from JSON
        try:
            payload = response.json()
            rates = payload["conversion_rates"]
            if clean_target not in rates:
                raise ValueError(f"Target currency '{clean_target}' was not found in exchange rates.")
            return float(rates[clean_target])
        except ValueError:
            raise
        except (KeyError, TypeError) as exc:
            raise RuntimeError("Received malformed JSON structure from the currency service.") from exc

    def calculate_international_payment(
        self,
        current_user: User,
        employee: Employee,
        cipher: AESEncryption,
        target_currency: str,
        base_currency: str = "CLP"
    ) -> dict[str, Any]:
        """
        Decrypts the employee's base salary via AESEncryption and converts it
        using real-time exchange rates.
        """
        rate = self.get_exchange_rate(current_user, base_currency, target_currency)
        decrypted_salary = float(cipher.decrypt(employee.get_salary_encrypted()))
        converted_amount = round(decrypted_salary * rate, 2)

        return {
            "employee_id": employee.get_employee_id(),
            "employee_name": employee.get_first_name(),
            "base_currency": base_currency.strip().upper(),
            "base_salary": decrypted_salary,
            "target_currency": target_currency.strip().upper(),
            "exchange_rate": rate,
            "converted_salary": converted_amount
        }