from models.accounts.roles.permission import Permission


class RolePermissionsRepository:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_all_permissions_for_all_roles(self) -> dict[int, list[Permission]]:
        query = """
            SELECT rp.role_id, p.id AS permission_id, p.permission_name
            FROM role_permissions rp
            JOIN permissions p ON rp.permission_id = p.id
        """
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            role_permissions = {}
            for row in rows:
                role_id = row["role_id"]
                permission = Permission(permission_id=row["permission_id"], permission_name=row["permission_name"])
                if role_id not in role_permissions:
                    role_permissions[role_id] = []
                role_permissions[role_id].append(permission)
            return role_permissions
        finally:
            cursor.close()

    def get_all_permissions_for_role(self, role_id: int) -> list[Permission]:
        query = """
            SELECT p.id AS permission_id, p.permission_name
            FROM permissions p
            JOIN role_permissions rp ON p.id = rp.permission_id
            WHERE rp.role_id = %s
        """
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(query, (role_id,))
            rows = cursor.fetchall()
            return [
                Permission(permission_id=row["permission_id"], permission_name=row["permission_name"])
                for row in rows
            ]
        finally:
            cursor.close()

    def add_permission_to_role(self, role_id: int, permission_id: int) -> None:
        query = "INSERT INTO role_permissions (role_id, permission_id) VALUES (%s, %s)"
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(query, (role_id, permission_id))
            self.db_connection.commit()
        finally:
            cursor.close()

    def add_list_of_permissions_to_role(self, role_id: int, permission_ids: list[int]) -> None:
        query = "INSERT INTO role_permissions (role_id, permission_id) VALUES (%s, %s)"
        cursor = self.db_connection.cursor()
        try:
            for permission_id in permission_ids:
                cursor.execute(query, (role_id, permission_id))
            self.db_connection.commit()
        finally:
            cursor.close()

    def remove_permission_from_role(self, role_id: int, permission_id: int) -> None:
        query = "DELETE FROM role_permissions WHERE role_id = %s AND permission_id = %s"
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(query, (role_id, permission_id))
            self.db_connection.commit()
        finally:
            cursor.close()

    def remove_list_of_permissions_from_role(self, role_id: int, permission_ids: list[int]) -> None:
        query = "DELETE FROM role_permissions WHERE role_id = %s AND permission_id = %s"
        cursor = self.db_connection.cursor()
        try:
            for permission_id in permission_ids:
                cursor.execute(query, (role_id, permission_id))
            self.db_connection.commit()
        finally:
            cursor.close()

    def remove_all_permissions_from_role(self, role_id: int) -> None:
        query = "DELETE FROM role_permissions WHERE role_id = %s"
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(query, (role_id,))
            self.db_connection.commit()
        finally:
            cursor.close()