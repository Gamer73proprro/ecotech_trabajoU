from mysql.connector import Error

from database.repositories.department.department_employees_repository import (
    DepartmentEmployeesRepository,
)
from database.repositories.entities.employee_repository import EmployeeRepository
from models.operation.department import Department


class DepartmentRepository:
    def __init__(
        self,
        db_connection,
        department_employees_repository: DepartmentEmployeesRepository,
        employee_repository: EmployeeRepository,
    ):
        self.db_connection = db_connection
        self.department_employees_repository = department_employees_repository
        self.employee_repository = employee_repository

    def _build_department(self, row: dict) -> Department:
        employee_ids = (
            self.department_employees_repository.get_employees_by_department_id(
                row["id"]
            )
        )
        employees = []
        for employee_id in employee_ids:
            employee = self.employee_repository.get_employee_by_id(employee_id)
            if employee is None:
                raise RuntimeError(
                    f"El departamento {row['id']} referencia un empleado inexistente."
                )
            employees.append(employee)

        return Department(
            department_id=row["id"],
            department_name=row["department_name"],
            manager_id=row["manager_id"],
            employees=employees,
        )

    def get_department_by_id(self, department_id: int) -> Department | None:
        if isinstance(department_id, bool) or not isinstance(department_id, int) or department_id <= 0:
            raise ValueError("Invalid department ID. It must be a positive integer.")

        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, department_name, manager_id
                FROM department
                WHERE id = %s
                """,
                (department_id,),
            )
            row = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        return self._build_department(row) if row else None

    def get_all_departments_for_manager_id(
        self,
        manager_id: int,
    ) -> list[Department]:
        if isinstance(manager_id, bool) or not isinstance(manager_id, int) or manager_id <= 0:
            raise ValueError("Invalid manager ID. It must be a positive integer.")

        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT id, department_name, manager_id
                FROM department
                WHERE manager_id = %s
                """,
                (manager_id,),
            )
            rows = cursor.fetchall()
        except Error:
            raise
        finally:
            cursor.close()

        return [self._build_department(row) for row in rows]

    def create_department(self, name: str, manager_id: int) -> int:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Invalid department name. It must be a non-empty string.")
        if isinstance(manager_id, bool) or not isinstance(manager_id, int) or manager_id <= 0:
            raise ValueError("Invalid manager ID. It must be a positive integer.")

        cursor = self.db_connection.cursor()
        query = "INSERT INTO department (department_name, manager_id) VALUES (%s, %s)"
        try:
            cursor.execute(query, (name.strip(), manager_id))
            self.db_connection.commit()
            return cursor.lastrowid
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def assing_manager_to_department(self, department_id: int, manager_id: int) -> None:
        if isinstance(department_id, bool) or not isinstance(department_id, int) or department_id <= 0:
            raise ValueError("Invalid department ID. It must be a positive integer.")
        if isinstance(manager_id, bool) or not isinstance(manager_id, int) or manager_id <= 0:
            raise ValueError("Invalid manager ID. It must be a positive integer.")

        cursor = self.db_connection.cursor()
        query = "UPDATE department SET manager_id = %s WHERE id = %s"
        cursor.execute(query, (manager_id, department_id))
        self.db_connection.commit()
        cursor.close()

    def remove_manager_from_department(self, department_id: int) -> None:
        if isinstance(department_id, bool) or not isinstance(department_id, int) or department_id <= 0:
            raise ValueError("Invalid department ID. It must be a positive integer.")

        cursor = self.db_connection.cursor()
        query = "UPDATE department SET manager_id = NULL WHERE id = %s"
        cursor.execute(query, (department_id,))
        self.db_connection.commit()
        cursor.close()
