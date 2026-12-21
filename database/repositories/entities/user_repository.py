from mysql.connector import Error, IntegrityError

from database.repositories.role.role_repository import RoleRepository
from models.accounts.roles.role import Role
from models.accounts.user import User
from utils.input_validator import InputValidator


class UserRepository:
    def __init__(self, db_connection, role_repository: RoleRepository):
        self.db_connection = db_connection
        self.role_repository = role_repository

    def _fetch_users(self, query: str, parameters: tuple) -> list[dict]:
        db_cursor = self.db_connection.cursor(dictionary=True)
        try:
            db_cursor.execute(query, parameters)
            return db_cursor.fetchall()
        except Error:
            raise
        finally:
            db_cursor.close()

    def _build_user(
        self,
        row: dict,
        roles_by_id: dict[int, Role] | None = None,
    ) -> User:
        if roles_by_id is None:
            role = self.role_repository.get_role_by_id(row["role_id"])
        else:
            role = roles_by_id.get(row["role_id"])

        if role is None:
            raise RuntimeError(
                f"El usuario {row['id']} referencia un rol inexistente."
            )

        return User(
            username=row["user_name"],
            role=role,
            email=row["email"],
            employee_id=row["employee_id"],
            account_enabled=bool(row["account_enabled"]),
        )

    def _build_users_from_rows(self, rows: list[dict]) -> list[User]:
        if not rows:
            return []

        roles_by_id = {
            role.get_role_id(): role
            for role in self.role_repository.get_all_roles()
        }
        return [self._build_user(row, roles_by_id) for row in rows]

    def get_list_of_users_by_email(self, email: str) -> list[User]:
        InputValidator.validate_text(email, "El email")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE email = %s
            """,
            (email.strip(),),
        )
        return self._build_users_from_rows(rows)

    def get_user_by_email(self, email: str) -> User | None:
        InputValidator.validate_text(email, "El email")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE email = %s
            """,
            (email.strip(),),
        )
        return self._build_user(rows[0]) if rows else None

    def get_user_credentials_by_email(
        self,
        email: str,
    ) -> tuple[User, str] | None:
        InputValidator.validate_text(email, "El email")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id,
                   account_enabled, password_hash
            FROM user
            WHERE email = %s
            """,
            (email.strip(),),
        )
        if not rows:
            return None
        return self._build_user(rows[0]), rows[0]["password_hash"]

    def get_user_by_id(self, user_id: int) -> User | None:
        InputValidator.validate_positive_int(user_id, "El ID de usuario")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE id = %s
            """,
            (user_id,),
        )
        return self._build_user(rows[0]) if rows else None

    def get_list_of_users_by_id(self, user_id: int) -> list[User]:
        InputValidator.validate_positive_int(user_id, "El ID de usuario")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE id = %s
            """,
            (user_id,),
        )
        return self._build_users_from_rows(rows)

    def get_user_by_employee_id(self, employee_id: int) -> User | None:
        InputValidator.validate_positive_int(employee_id, "El ID de empleado")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE employee_id = %s
            """,
            (employee_id,),
        )
        return self._build_user(rows[0]) if rows else None

    def get_list_of_users_by_employee_id(self, employee_id: int) -> list[User]:
        InputValidator.validate_positive_int(employee_id, "El ID de empleado")
        rows = self._fetch_users(
            """
            SELECT id, user_name, role_id, email, employee_id, account_enabled
            FROM user
            WHERE employee_id = %s
            """,
            (employee_id,),
        )
        return self._build_users_from_rows(rows)

    def create_user(
        self,
        user_name: str,
        role_id: int,
        email: str,
        employee_id: int,
        password_hash: str,
    ) -> int:
        db_cursor = self.db_connection.cursor()
        try:
            db_cursor.execute(
                """
                INSERT INTO user
                    (user_name, role_id, email, employee_id, password_hash)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    user_name.strip(),
                    role_id,
                    email.strip(),
                    employee_id,
                    password_hash,
                ),
            )
            self.db_connection.commit()
            return db_cursor.lastrowid
        except IntegrityError as error:
            self.db_connection.rollback()
            raise ValueError(
                "El usuario, email o empleado ya se encuentran registrados."
            ) from error
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            db_cursor.close()

    def update_user(
        self,
        user_id: int,
        user_name: str | None = None,
        role_id: int | None = None,
        email: str | None = None,
        password_hash: str | None = None,
    ) -> bool:
        InputValidator.validate_positive_int(user_id, "El ID de usuario")

        updates = {}
        if user_name is not None:
            InputValidator.validate_text(user_name, "El nombre de usuario")
            updates["user_name"] = user_name.strip()
        if role_id is not None:
            InputValidator.validate_positive_int(role_id, "El ID de rol")
            updates["role_id"] = role_id
        if email is not None:
            InputValidator.validate_text(email, "El email")
            updates["email"] = email.strip()
        if password_hash is not None:
            InputValidator.validate_text(password_hash, "El hash de contraseña")
            updates["password_hash"] = password_hash

        if not updates:
            raise ValueError("Debe proporcionar al menos un campo para actualizar.")

        set_clause = ", ".join(f"{column} = %s" for column in updates)
        parameters = tuple(updates.values()) + (user_id,)

        db_cursor = self.db_connection.cursor()
        try:
            db_cursor.execute(
                f"UPDATE user SET {set_clause} WHERE id = %s",
                parameters,
            )
            self.db_connection.commit()
            return db_cursor.rowcount > 0
        except IntegrityError as error:
            self.db_connection.rollback()
            raise ValueError(
                "El email o empleado ya se encuentra asociado a otro usuario."
            ) from error
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            db_cursor.close()

    def deactivate_user(self, user_id: int) -> bool:
        db_cursor = self.db_connection.cursor()
        try:
            db_cursor.execute(
                "UPDATE user SET account_enabled = FALSE "
                "WHERE id = %s AND account_enabled = TRUE",
                (user_id,),
            )
            self.db_connection.commit()
            return db_cursor.rowcount > 0
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            db_cursor.close()

    def activate_user(self, user_id: int) -> bool:
        db_cursor = self.db_connection.cursor()
        try:
            db_cursor.execute(
                "UPDATE user SET account_enabled = TRUE "
                "WHERE id = %s AND account_enabled = FALSE",
                (user_id,),
            )
            self.db_connection.commit()
            return db_cursor.rowcount > 0
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            db_cursor.close()
