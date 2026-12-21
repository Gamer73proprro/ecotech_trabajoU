from utils.input_validator import InputValidator
from database.repositories.entities.user_repository import UserRepository
from models.accounts.user import User
from security.auth.pass_hasher import PassHasher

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

    def create_user(self, username: str, email: str, employee_id: int, password_hash: str, role_id: int):
        InputValidator.validate_text(username, "El nombre de usuario")
        InputValidator.validate_text(email, "El email")
        InputValidator.validate_positive_int(employee_id, "El ID de empleado")
        InputValidator.validate_text(password_hash, "El hash de contraseña")
        InputValidator.validate_positive_int(role_id, "El ID de rol")

        return self.user_repository.create_user(username, role_id, email, employee_id, password_hash)

    def update_user(self, user_id: int, username: str | None, email: str | None, password_hash: str | None, role_id : int | None):
        InputValidator.validate_positive_int(user_id, "El ID de usuario")

        if username is not None:
            InputValidator.validate_text(username, "El nombre de usuario")

        if email is not None:
            InputValidator.validate_text(email, "El email")
            InputValidator.validate_email(email)

        if password_hash is not None:
            InputValidator.validate_text(password_hash, "El hash de contraseña")

        if role_id is not None:
            InputValidator.validate_positive_int(role_id, "El ID de rol")

        return self.user_repository.update_user(user_id, user_name=username, email=email,
                                                password_hash=password_hash,
                                                role_id=role_id)

    def deactivate_user(self, user_id: int) -> bool:
        InputValidator.validate_positive_int(user_id, "El ID de usuario")

        return self.user_repository.deactivate_user(user_id)

    def activate_user(self, user_id: int) -> bool:
        InputValidator.validate_positive_int(user_id, "El ID de usuario")

        return self.user_repository.activate_user(user_id)
