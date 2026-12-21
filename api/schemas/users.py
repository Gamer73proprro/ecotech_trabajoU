from pydantic import BaseModel, Field, field_validator, model_validator

from utils.input_validator import InputValidator


def _validate_username(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not InputValidator.validate_username(cleaned):
        raise ValueError("El nombre de usuario debe tener entre 3 y 20 caracteres.")
    return cleaned


def _validate_email(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not InputValidator.validate_email(cleaned):
        raise ValueError("El email no tiene un formato válido.")
    return cleaned


def _validate_password(value: str | None) -> str | None:
    if value is None:
        return None
    if not InputValidator.validate_password(value):
        raise ValueError("La contraseña debe tener al menos ocho caracteres, letras y números.")
    return value


class UserCreateRequest(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: str = Field(min_length=3, max_length=254)
    employee_id: int = Field(gt=0, strict=True)
    role_id: int = Field(gt=0, strict=True)
    password: str = Field(min_length=8, max_length=128)

    _normalize_username = field_validator("username")(_validate_username)
    _normalize_email = field_validator("email")(_validate_email)
    _validate_password = field_validator("password")(_validate_password)


class UserUpdateRequest(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=20)
    email: str | None = Field(default=None, min_length=3, max_length=254)
    role_id: int | None = Field(default=None, gt=0, strict=True)
    password: str | None = Field(default=None, min_length=8, max_length=128)

    _normalize_username = field_validator("username")(_validate_username)
    _normalize_email = field_validator("email")(_validate_email)
    _validate_password = field_validator("password")(_validate_password)

    @model_validator(mode="after")
    def require_at_least_one_update(self) -> "UserUpdateRequest":
        if all(
            value is None
            for value in (self.username, self.email, self.role_id, self.password)
        ):
            raise ValueError("Debe proporcionar al menos un campo para actualizar.")
        return self


class UserResponse(BaseModel):
    user_id: int | None = None
    username: str
    email: str
    employee_id: int
    role_name: str
    account_enabled: bool


class UserCreateResponse(BaseModel):
    user_id: int


class UserStateResponse(BaseModel):
    user_id: int
    account_enabled: bool
