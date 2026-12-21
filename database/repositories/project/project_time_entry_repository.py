from datetime import date

from mysql.connector import Error

from database.repositories.entities.employee_repository import EmployeeRepository
from database.repositories.project.project_repository import ProjectRepository
from models.operation.project_time_entry import ProjectTimeEntry
from utils.input_validator import InputValidator


class ProjectTimeEntryRepository:
    def __init__(
        self,
        db_connection,
        project_repository: ProjectRepository,
        employee_repository: EmployeeRepository,
    ):
        self.db_connection = db_connection
        self.project_repository = project_repository
        self.employee_repository = employee_repository

    def _build_time_entry(self, row: dict) -> ProjectTimeEntry:
        project = self.project_repository.get_project_by_id(row["project_id"])
        if project is None:
            raise RuntimeError(
                f"El registro de tiempo {row['id']} referencia un proyecto inexistente."
            )

        employee = self.employee_repository.get_employee_by_id(row["employee_id"])
        if employee is None:
            raise RuntimeError(
                f"El registro de tiempo {row['id']} referencia un empleado inexistente."
            )

        return ProjectTimeEntry(
            time_entry_id=row["id"],
            project_id=row["project_id"],
            employee_id=row["employee_id"],
            project=project,
            employee=employee,
            work_date=row["work_date"],
            minutes_worked=row["minutes_worked"],
            description=row["description"],
        )

    def add_time_entry_to_project(
        self,
        project_id: int,
        employee_id: int,
        minutes_worked: int,
        work_date: date | str,
        description: str | None = None,
    ) -> None:
        InputValidator.validate_positive_int(project_id, "El ID del proyecto")
        InputValidator.validate_positive_int(employee_id, "El ID del empleado")
        InputValidator.validate_work_time(minutes_worked)

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO project_time_entry
                    (project_id, employee_id, work_date, minutes_worked, description)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (project_id, employee_id, work_date, minutes_worked, description),
            )
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def remove_time_entry_from_project(self, time_entry_id: int) -> bool:
        InputValidator.validate_positive_int(
            time_entry_id,
            "El ID del registro de tiempo",
        )
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "DELETE FROM project_time_entry WHERE id = %s",
                (time_entry_id,),
            )
            self.db_connection.commit()
            return cursor.rowcount > 0
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def update_time_entry(
        self,
        time_entry_id: int,
        minutes_worked: int,
        work_date: date | str,
        description: str | None = None,
    ) -> bool:
        InputValidator.validate_positive_int(
            time_entry_id,
            "El ID del registro de tiempo",
        )
        InputValidator.validate_work_time(minutes_worked)

        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "SELECT id FROM project_time_entry WHERE id = %s FOR UPDATE",
                (time_entry_id,),
            )
            if cursor.fetchone() is None:
                self.db_connection.rollback()
                return False

            cursor.execute(
                """
                UPDATE project_time_entry
                SET minutes_worked = %s, work_date = %s, description = %s
                WHERE id = %s
                """,
                (minutes_worked, work_date, description, time_entry_id),
            )
            self.db_connection.commit()
            return True
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def get_all_time_entries_for_employee(
        self,
        employee_id: int,
    ) -> list[ProjectTimeEntry]:
        InputValidator.validate_positive_int(employee_id, "El ID del empleado")
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, project_id, employee_id, work_date, minutes_worked,
                       description
                FROM project_time_entry
                WHERE employee_id = %s
                """,
                (employee_id,),
            )
            rows = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [self._build_time_entry(row) for row in rows]

    def get_all_time_entries_for_project_and_employee(
        self,
        project_id: int,
        employee_id: int,
    ) -> list[ProjectTimeEntry]:
        InputValidator.validate_positive_int(project_id, "El ID del proyecto")
        InputValidator.validate_positive_int(employee_id, "El ID del empleado")
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, project_id, employee_id, work_date, minutes_worked,
                       description
                FROM project_time_entry
                WHERE project_id = %s AND employee_id = %s
                """,
                (project_id, employee_id),
            )
            rows = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [self._build_time_entry(row) for row in rows]

    def get_all_time_entries_for_project(
        self,
        project_id: int,
    ) -> list[ProjectTimeEntry]:
        InputValidator.validate_positive_int(project_id, "El ID del proyecto")
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, project_id, employee_id, work_date, minutes_worked,
                       description
                FROM project_time_entry
                WHERE project_id = %s
                """,
                (project_id,),
            )
            rows = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [self._build_time_entry(row) for row in rows]
