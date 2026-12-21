from models.accounts.roles.permission import Permission

class PermissionRepository:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_permission_by_id(self, permission_id: int) -> Permission | None:
        query = "SELECT * FROM permissions WHERE permission_id = %s"
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(query, (permission_id,))
            row = cursor.fetchone()
            if row:
                return Permission(permission_id=row["permission_id"], permission_name=row["permission_name"])
            else:
                return None
        finally:
            cursor.close()

    def get_permission_by_name(self, permission_name: str) -> Permission | None:
        query = "SELECT * FROM permissions WHERE permission_name = %s"
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(query, (permission_name.strip(),))
            row = cursor.fetchone()
            if row:
                return Permission(permission_id=row["permission_id"], permission_name=row["permission_name"])
            else:
                return None
        finally:
            cursor.close()

    def get_all_permissions(self) -> list[Permission]:
        query = "SELECT * FROM permissions"
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(query)
            rows = cursor.fetchall()
            return [
                Permission(permission_id=row["permission_id"], permission_name=row["permission_name"])
                for row in rows
            ]
        finally:
            cursor.close()

    def create_permission(self, permission_name: str) -> int:
        query = "INSERT INTO permissions (permission_name) VALUES (%s)"
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(query, (permission_name.strip(),))
            self.db_connection.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def delete_permission(self, permission_id: int) -> None:
        query = "DELETE FROM permissions WHERE permission_id = %s"
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(query, (permission_id,))
            self.db_connection.commit()
        finally:
            cursor.close()