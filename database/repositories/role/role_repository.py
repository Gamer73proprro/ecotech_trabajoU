from models.accounts.roles.role import Role
from database.repositories.role.role_permissions_repository import RolePermissionsRepository
from utils.input_validator import InputValidator

class RoleRepository:
    def __init__(
        self,
        db_connection,
        role_permissions_repository: RolePermissionsRepository,
    ):
        self.db_connection = db_connection
        self.role_permissions_repository = role_permissions_repository

    def get_role_by_id(self, role_id: int) -> Role | None:
        if isinstance(role_id, bool) or not isinstance(role_id, int) or role_id <= 0:
            raise ValueError("El ID del rol debe ser un entero positivo.")

        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id AS role_id, role_name
                FROM role
                WHERE id = %s
                """,
                (role_id,),
            )
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            return None

        permissions = self.role_permissions_repository.get_all_permissions_for_role(
            row["role_id"]
        )
        return Role(
            role_name=row["role_name"],
            role_id=row["role_id"],
            permissions=permissions,
        )

    def get_role_by_name(self, role_name: str) -> Role | None:
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id AS role_id, role_name
                FROM role
                WHERE role_name = %s
                """,
                (role_name.strip(),),
            )
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            return None

        permissions = self.role_permissions_repository.get_all_permissions_for_role(
            row["role_id"]
        )
        return Role(
            role_name=row["role_name"],
            role_id=row["role_id"],
            permissions=permissions,
        )

    def get_all_roles(self) -> list[Role]:
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id AS role_id, role_name
                FROM role
                """
            )
            role_rows = cursor.fetchall()
        finally:
            cursor.close()

        permissions_by_role = (
            self.role_permissions_repository.get_all_permissions_for_all_roles()
        )
        return [
            Role(
                role_name=row["role_name"],
                role_id=row["role_id"],
                permissions=permissions_by_role.get(row["role_id"], []),
            )
            for row in role_rows
        ]

    def create_role_only(self, role_name: str) -> int:
        InputValidator.validate_text(role_name, "El nombre del rol")
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO role (role_name) VALUES (%s)",
                (role_name.strip(),),
            )
            self.db_connection.commit()
            return cursor.lastrowid
        except Exception as e:
            self.db_connection.rollback()
            raise e
        finally:
            cursor.close()

    def create_role_with_permissions(self, role_name: str, permission_ids: list[int]) -> int:
        InputValidator.validate_text(role_name, "El nombre del rol")
        if not isinstance(permission_ids, list) or not all(isinstance(pid, int) and pid > 0 for pid in permission_ids):
            raise ValueError("Los IDs de permisos deben ser una lista de enteros positivos.")

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO role (role_name) VALUES (%s)",
                (role_name.strip(),),
            )
            role_id = cursor.lastrowid

            for permission_id in permission_ids:
                cursor.execute(
                    "INSERT INTO role_permissions (role_id, permission_id) VALUES (%s, %s)",
                    (role_id, permission_id),
                )

            self.db_connection.commit()
            return role_id
        except Exception as e:
            self.db_connection.rollback()
            raise e
        finally:
            cursor.close()