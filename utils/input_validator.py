import re

class InputValidator:
    MIN_WORK_TIME_MINUTES = 30
    MAX_WORK_TIME_MINUTES = 12 * 60

    @staticmethod
    def validate_username(username: str) -> bool:
        return bool(username) and 3 <= len(username) <= 20

    @staticmethod
    def validate_email(email: str) -> bool:
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        return re.match(email_regex, email) is not None

    @staticmethod
    def validate_password(password: str) -> bool:
        return len(password) >= 8 and any(char.isdigit() for char in password) and any(char.isalpha() for char in password)

    @staticmethod
    def validate_positive_int(value, field_name):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{field_name} debe ser un entero positivo.")

    @staticmethod
    def validate_work_time(minutes_worked: int) -> None:
        if (
            isinstance(minutes_worked, bool)
            or not isinstance(minutes_worked, int)
            or not InputValidator.MIN_WORK_TIME_MINUTES
            <= minutes_worked
            <= InputValidator.MAX_WORK_TIME_MINUTES
        ):
            raise ValueError(
                "El tiempo trabajado debe estar entre "
                f"{InputValidator.MIN_WORK_TIME_MINUTES} y "
                f"{InputValidator.MAX_WORK_TIME_MINUTES} minutos."
            )

    @staticmethod
    def validate_text(value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} no puede estar vacío.")

    @staticmethod
    def validate_city_name(city: str) -> str:
        if not city or not isinstance(city, str):
            raise ValueError("City name cannot be empty.")
        cleaned = city.strip()
        if not re.match(r"^[a-zA-ZÀ-ÿ\s-]{2,60}$", cleaned):
            raise ValueError("City name contains invalid characters.")
        return cleaned

    @staticmethod
    def validate_currency_code(code: str) -> str:
        if not code or not isinstance(code, str):
            raise ValueError("Currency code cannot be empty.")
        cleaned = code.strip().upper()
        if not re.match(r"^[A-Z]{3}$", cleaned):
            raise ValueError("Currency code must be a 3-letter ISO code (e.g., USD, EUR, CLP).")
        return cleaned
