from mysql.connector import IntegrityError

from api.services.errors import ConflictError, NotFoundError
from database.repositories.department.department_employees_repository import (
    DepartmentEmployeesRepository,
)
from database.repositories.department.department_repository import DepartmentRepository
from database.repositories.entities.employee_repository import EmployeeRepository
from database.repositories.entities.manager_repository import ManagerRepository
from models.operation.department import Department


class DepartmentService:
    def __init__(
        self,
        department_repository: DepartmentRepository,
        manager_repository: ManagerRepository,
        employee_repository: EmployeeRepository,
        department_employees_repository: DepartmentEmployeesRepository,
    ):
        self.department_repository = department_repository
        self.manager_repository = manager_repository
        self.employee_repository = employee_repository
        self.department_employees_repository = department_employees_repository

    def get_department(self, department_id: int) -> Department:
        department = self.department_repository.get_department_by_id(department_id)
        if department is None:
            raise NotFoundError("No se encontró el departamento.")
        return department

    def create_department(self, name: str, manager_id: int) -> int:
        if self.manager_repository.get_manager_by_id(manager_id) is None:
            raise NotFoundError("No se encontró el manager.")
        try:
            return self.department_repository.create_department(name, manager_id)
        except IntegrityError as error:
            raise ConflictError(
                "No se pudo crear el departamento por un conflicto de datos."
            ) from error

    def assign_manager(self, department_id: int, manager_id: int) -> Department:
        self.get_department(department_id)
        if self.manager_repository.get_manager_by_id(manager_id) is None:
            raise NotFoundError("No se encontró el manager.")

        self.department_repository.assing_manager_to_department(
            department_id,
            manager_id,
        )
        return self.get_department(department_id)

    def add_employee(self, department_id: int, employee_id: int) -> None:
        self.get_department(department_id)
        if self.employee_repository.get_employee_by_id(employee_id) is None:
            raise NotFoundError("No se encontró el empleado.")
        try:
            self.department_employees_repository.add_employee_to_department(
                department_id,
                employee_id,
            )
        except IntegrityError as error:
            raise ConflictError(
                "El empleado ya está asociado al departamento."
            ) from error

    def remove_employee(self, department_id: int, employee_id: int) -> None:
        department = self.get_department(department_id)
        if all(
            employee.get_employee_id() != employee_id
            for employee in department.get_employees()
        ):
            raise NotFoundError("El empleado no está asociado al departamento.")
        self.department_employees_repository.remove_employee_from_department(
            department_id,
            employee_id,
        )
