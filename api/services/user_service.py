from utils.input_validator import InputValidator
from database.repositories.entities.user_repository import UserRepository
from models.accounts.user import User
from security.auth.pass_hasher import PassHasher
from api.services.errors import (
    ConflictError,
    InvalidOperationError,
    NotFoundError,
)

class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def get_user(self, email: str | None = None, user_id: int | None = None):
        if email is not None:
            InputValidator.validate_text(email, "El email")
            return self.user_repository.get_user_by_email(email)

        if user_id is not None:
            InputValidator.validate_positive_int(user_id, "El ID de usuario")
            return self.user_repository.get_user_by_id(user_id)

        raise ValueError("Se debe proporcionar un email o un ID de usuario.")

    def require_user(self, email: str | None = None, user_id: int | None = None) -> User:
        user = self.get_user(email=email, user_id=user_id)
        if user is None:
            raise NotFoundError("No se encontró el usuario.")
        return user

    def authenticate_user(self, email: str, password: str) -> User | None:
        if not isinstance(email, str) or not InputValidator.validate_email(email.strip()):
            return None

        credentials = self.user_repository.get_user_credentials_by_email(email)
        if credentials is None:
            return None

        user, password_hash = credentials
        if not PassHasher.verify_password(password, password_hash):
            return None
        return user

    def create_user(
        self,
        username: str,
        email: str,
        employee_id: int,
        password: str,
        role_id: int,
    ) -> int:
        try:
            if not InputValidator.validate_username(username.strip()):
                raise InvalidOperationError(
                    "El nombre de usuario debe tener entre 3 y 20 caracteres."
                )
            if not InputValidator.validate_email(email.strip()):
                raise InvalidOperationError("El email no tiene un formato válido.")
            InputValidator.validate_positive_int(employee_id, "El ID de empleado")
            InputValidator.validate_positive_int(role_id, "El ID de rol")
            password_hash = PassHasher.hash_password(password)
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        try:
            return self.user_repository.create_user(
                username,
                role_id,
                email,
                employee_id,
                password_hash,
            )
        except ValueError as error:
            raise ConflictError(
                "No se pudo crear el usuario por un conflicto con datos existentes."
            ) from error

    def update_user(
        self,
        user_id: int,
        username: str | None,
        email: str | None,
        password: str | None,
        role_id: int | None,
    ) -> User:
        try:
            InputValidator.validate_positive_int(user_id, "El ID de usuario")
            if username is not None and not InputValidator.validate_username(username.strip()):
                raise InvalidOperationError(
                    "El nombre de usuario debe tener entre 3 y 20 caracteres."
                )
            if email is not None and not InputValidator.validate_email(email.strip()):
                raise InvalidOperationError("El email no tiene un formato válido.")
            if role_id is not None:
                InputValidator.validate_positive_int(role_id, "El ID de rol")
            password_hash = (
                PassHasher.hash_password(password) if password is not None else None
            )
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        try:
            updated = self.user_repository.update_user(
                user_id,
                user_name=username,
                email=email,
                password_hash=password_hash,
                role_id=role_id,
            )
        except ValueError as error:
            raise ConflictError(
                "No se pudo actualizar el usuario por un conflicto con datos existentes."
            ) from error
        if not updated:
            raise NotFoundError("No se encontró el usuario o no hubo cambios.")
        return self.require_user(user_id=user_id)

    def deactivate_user(self, user_id: int) -> bool:
        try:
            InputValidator.validate_positive_int(user_id, "El ID de usuario")
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        if not self.user_repository.deactivate_user(user_id):
            raise NotFoundError(
                "No se pudo desactivar el usuario; puede que no exista o ya esté inactivo."
            )
        return True

    def activate_user(self, user_id: int) -> bool:
        try:
            InputValidator.validate_positive_int(user_id, "El ID de usuario")
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        if not self.user_repository.activate_user(user_id):
            raise NotFoundError(
                "No se pudo activar el usuario; puede que no exista o ya esté activo."
            )
        return True
