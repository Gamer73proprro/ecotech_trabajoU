from mysql.connector import Error

from database.repositories.department.department_repository import DepartmentRepository
from database.repositories.entities.employee_repository import EmployeeRepository
from models.staff.manager import Manager
from utils.input_validator import InputValidator


class ManagerRepository:
    def __init__(
        self,
        db_connection,
        employee_repository: EmployeeRepository,
        department_repository: DepartmentRepository,
    ):
        self.db_connection = db_connection
        self.employee_repository = employee_repository
        self.department_repository = department_repository

    def _build_manager(self, row: dict) -> Manager:
        employee = self.employee_repository.get_employee_by_id(row["employee_id"])
        if employee is None:
            raise RuntimeError(
                f"El manager {row['id']} referencia un empleado inexistente."
            )

        return Manager(
            employee_id=employee.get_employee_id(),
            first_name=employee.get_first_name(),
            last_name=employee.get_last_name(),
            employee_email=employee.get_email(),
            hire_date=employee.get_hire_date(),
            job_title=employee.get_job_title(),
            salary_encrypted=employee.get_salary_encrypted(),
            salary_currency_encrypted=employee.get_salary_currency_encrypted(),
            manager_id=row["id"],
            departments_managed_id=[
                department.get_department_id()
                for department in self.department_repository.get_all_departments_for_manager_id(
                    row["id"]
                )
            ],
        )

    def get_manager_by_id(self, manager_id: int) -> Manager | None:
        InputValidator.validate_positive_int(manager_id, "El ID del manager")
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, employee_id FROM manager WHERE id = %s",
                (manager_id,),
            )
            row = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        return self._build_manager(row) if row else None

    def get_manager_by_employee_id(self, employee_id: int) -> Manager | None:
        InputValidator.validate_positive_int(employee_id, "El ID del empleado")
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, employee_id FROM manager WHERE employee_id = %s",
                (employee_id,),
            )
            row = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        return self._build_manager(row) if row else None

    def create_manager(self, employee_id: int) -> int:
        InputValidator.validate_positive_int(employee_id, "El ID del empleado")
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO manager (employee_id) VALUES (%s)",
                (employee_id,),
            )
            self.db_connection.commit()
            return cursor.lastrowid
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()
