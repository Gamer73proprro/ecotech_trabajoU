from mysql.connector import Error


class ProjectDepartmentsRepository:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def add_department_to_project(self, project_id: int, department_id: int) -> None:
        cursor = self.db_connection.cursor()
        query = "INSERT INTO project_departments (project_id, department_id) VALUES (%s, %s)"
        try:
            cursor.execute(query, (project_id, department_id))
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def remove_department_from_project(self, project_id: int, department_id: int) -> None:
        cursor = self.db_connection.cursor()
        query = "DELETE FROM project_departments WHERE project_id = %s AND department_id = %s"
        try:
            cursor.execute(query, (project_id, department_id))
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def get_departments_by_project_id(self, project_id: int) -> list[int]:
        cursor = self.db_connection.cursor()
        query = "SELECT department_id FROM project_departments WHERE project_id = %s"
        try:
            cursor.execute(query, (project_id,))
            results = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [row[0] for row in results]

    def get_projects_by_department_id(self, department_id: int) -> list[int]:
        cursor = self.db_connection.cursor()
        query = "SELECT project_id FROM project_departments WHERE department_id = %s"
        try:
            cursor.execute(query, (department_id,))
            results = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [row[0] for row in results]