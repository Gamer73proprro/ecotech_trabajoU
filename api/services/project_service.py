from datetime import date

from mysql.connector import IntegrityError

from api.services.errors import (
    ConflictError,
    ForbiddenError,
    InvalidOperationError,
    NotFoundError,
)
from database.repositories.department.department_repository import DepartmentRepository
from database.repositories.entities.employee_repository import EmployeeRepository
from database.repositories.project.project_departments_repository import (
    ProjectDepartmentsRepository,
)
from database.repositories.project.project_repository import ProjectRepository
from database.repositories.project.project_time_entry_repository import (
    ProjectTimeEntryRepository,
)
from models.accounts.user import User
from models.operation.project import Project
from models.operation.project_time_entry import ProjectTimeEntry
from utils.input_validator import InputValidator


class ProjectService:
    def __init__(
        self,
        project_repository: ProjectRepository,
        department_repository: DepartmentRepository,
        employee_repository: EmployeeRepository,
        project_departments_repository: ProjectDepartmentsRepository,
        time_entry_repository: ProjectTimeEntryRepository,
    ):
        self.project_repository = project_repository
        self.department_repository = department_repository
        self.employee_repository = employee_repository
        self.project_departments_repository = project_departments_repository
        self.time_entry_repository = time_entry_repository

    def get_project(self, project_id: int) -> Project:
        project = self.project_repository.get_project_by_id(project_id)
        if project is None:
            raise NotFoundError("No se encontró el proyecto.")
        return project

    def create_project(
        self,
        project_name: str,
        project_description: str,
        start_date: date,
        end_date: date,
    ) -> int:
        if end_date < start_date:
            raise InvalidOperationError(
                "La fecha de término no puede ser anterior a la fecha de inicio."
            )
        try:
            return self.project_repository.create_project(
                project_name,
                project_description,
                start_date,
                end_date,
            )
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error

    def add_department(self, project_id: int, department_id: int) -> Project:
        self.get_project(project_id)
        if self.department_repository.get_department_by_id(department_id) is None:
            raise NotFoundError("No se encontró el departamento.")
        try:
            self.project_departments_repository.add_department_to_project(
                project_id,
                department_id,
            )
        except IntegrityError as error:
            raise ConflictError(
                "El departamento ya está asociado al proyecto."
            ) from error
        return self.get_project(project_id)

    def remove_department(self, project_id: int, department_id: int) -> None:
        project = self.get_project(project_id)
        if department_id not in project.get_departments_assigned_ids():
            raise NotFoundError("El departamento no está asociado al proyecto.")
        self.project_departments_repository.remove_department_from_project(
            project_id,
            department_id,
        )

    def create_time_entry(
        self,
        project_id: int,
        current_user: User,
        minutes_worked: int,
        work_date: date,
        description: str | None,
    ) -> None:
        try:
            InputValidator.validate_work_time(minutes_worked)
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        self.get_project(project_id)
        employee_id = current_user.get_employee_id()
        if self.employee_repository.get_employee_by_id(employee_id) is None:
            raise NotFoundError("No se encontró el empleado.")
        self.time_entry_repository.add_time_entry_to_project(
            project_id=project_id,
            employee_id=employee_id,
            minutes_worked=minutes_worked,
            work_date=work_date,
            description=description,
        )

    def get_project_time_entries(self, project_id: int) -> list[ProjectTimeEntry]:
        self.get_project(project_id)
        return self.time_entry_repository.get_all_time_entries_for_project(project_id)

    def get_employee_time_entries(
        self,
        project_id: int,
        employee_id: int,
    ) -> list[ProjectTimeEntry]:
        self.get_project(project_id)
        if self.employee_repository.get_employee_by_id(employee_id) is None:
            raise NotFoundError("No se encontró el empleado.")
        return self.time_entry_repository.get_all_time_entries_for_project_and_employee(
            project_id,
            employee_id,
        )

    def get_my_time_entries(self, current_user: User) -> list[ProjectTimeEntry]:
        return self.time_entry_repository.get_all_time_entries_for_employee(
            current_user.get_employee_id()
        )

    def _get_project_time_entry(
        self,
        project_id: int,
        time_entry_id: int,
    ) -> ProjectTimeEntry:
        entries = self.get_project_time_entries(project_id)
        entry = next(
            (item for item in entries if item.get_time_entry_id() == time_entry_id),
            None,
        )
        if entry is None:
            raise NotFoundError("No se encontró el registro de tiempo.")
        return entry

    @staticmethod
    def _require_time_entry_access(
        entry: ProjectTimeEntry,
        current_user: User,
    ) -> None:
        if (
            entry.get_employee_id() != current_user.get_employee_id()
            and not current_user.get_role().have_permission("user_management")
        ):
            raise ForbiddenError(
                "No tienes permiso para modificar este registro de tiempo."
            )

    def update_time_entry(
        self,
        project_id: int,
        time_entry_id: int,
        current_user: User,
        minutes_worked: int,
        work_date: date,
        description: str | None,
    ) -> ProjectTimeEntry:
        try:
            InputValidator.validate_work_time(minutes_worked)
        except ValueError as error:
            raise InvalidOperationError(str(error)) from error
        entry = self._get_project_time_entry(project_id, time_entry_id)
        self._require_time_entry_access(entry, current_user)
        if not self.time_entry_repository.update_time_entry(
            time_entry_id=time_entry_id,
            minutes_worked=minutes_worked,
            work_date=work_date,
            description=description,
        ):
            raise NotFoundError("No se encontró el registro de tiempo.")
        return ProjectTimeEntry(
            time_entry_id=time_entry_id,
            project_id=project_id,
            employee_id=entry.get_employee_id(),
            project=entry.get_project(),
            employee=entry.get_employee(),
            work_date=work_date,
            minutes_worked=minutes_worked,
            description=description,
        )

    def delete_time_entry(
        self,
        project_id: int,
        time_entry_id: int,
        current_user: User,
    ) -> None:
        entry = self._get_project_time_entry(project_id, time_entry_id)
        self._require_time_entry_access(entry, current_user)
        if not self.time_entry_repository.remove_time_entry_from_project(
            time_entry_id
        ):
            raise NotFoundError("No se encontró el registro de tiempo.")
