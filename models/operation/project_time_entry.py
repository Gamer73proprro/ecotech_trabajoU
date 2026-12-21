from datetime import date

from models.operation.project import Project
from models.staff.employee import Employee


class ProjectTimeEntry:
    def __init__(
        self,
        time_entry_id: int,
        project_id: int,
        employee_id: int,
        project: Project,
        employee: Employee,
        work_date: date,
        minutes_worked: int,
        description: str | None,
    ):
        self.__time_entry_id = time_entry_id
        self.__project_id = project_id
        self.__employee_id = employee_id
        self.__project = project
        self.__employee = employee
        self.__work_date = work_date
        self.__minutes_worked = minutes_worked
        self.__description = description

    def get_time_entry_id(self) -> int:
        return self.__time_entry_id

    def get_project_id(self) -> int:
        return self.__project_id

    def get_employee_id(self) -> int:
        return self.__employee_id

    def get_project(self) -> Project:
        return self.__project

    def get_employee(self) -> Employee:
        return self.__employee

    def get_work_date(self) -> date:
        return self.__work_date

    def get_minutes_worked(self) -> int:
        return self.__minutes_worked

    def get_description(self) -> str | None:
        return self.__description
