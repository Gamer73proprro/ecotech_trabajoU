from datetime import date

from mysql.connector import Error

from database.repositories.project.project_departments_repository import (
    ProjectDepartmentsRepository,
)
from models.operation.project import Project
from utils.input_validator import InputValidator


class ProjectRepository:
    def __init__(
        self,
        db_connection,
        project_departments_repository: ProjectDepartmentsRepository,
    ):
        self.db_connection = db_connection
        self.project_departments_repository = project_departments_repository

    def get_project_by_id(self, project_id: int) -> Project | None:
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, project_name, description_of_project
                FROM project
                WHERE id = %s
                """,
                (project_id,),
            )
            project_row = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        if project_row is None:
            return None

        department_ids = (
            self.project_departments_repository.get_departments_by_project_id(
                project_row["id"]
            )
        )
        return Project(
            project_name=project_row["project_name"],
            project_description=project_row["description_of_project"],
            departments_assigned_ids=department_ids,
        )

    def create_project(
        self,
        project_name: str,
        project_description: str,
        start_date: date,
        end_date: date,
    ) -> int:
        InputValidator.validate_text(project_name, "El nombre del proyecto")
        InputValidator.validate_text(
            project_description,
            "La descripción del proyecto",
        )
        if not isinstance(start_date, date) or not isinstance(end_date, date):
            raise ValueError("Las fechas del proyecto deben ser fechas válidas.")
        if end_date < start_date:
            raise ValueError("La fecha de término no puede ser anterior a la de inicio.")

        cursor = self.db_connection.cursor()
        query = """
            INSERT INTO project
                (project_name, description_of_project, start_project_date, end_project_date)
            VALUES (%s, %s, %s, %s)
        """
        try:
            cursor.execute(
                query,
                (
                    project_name.strip(),
                    project_description.strip(),
                    start_date,
                    end_date,
                ),
            )
            self.db_connection.commit()
            return cursor.lastrowid
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def update_project(self, project_name: str, project_description: str, start_date: str, end_date: str, budget: float, project_id: int) -> None:
        cursor = self.db_connection.cursor()
        query = """
            UPDATE project
            SET project_name = %s, start_date = %s, end_date = %s, budget = %s
            WHERE id = %s
        """
        try:
            cursor.execute(query, (project_name, start_date, end_date, budget, project_id))
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()
