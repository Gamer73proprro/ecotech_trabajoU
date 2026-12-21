from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from mysql.connector import Error

from database.conection import connect_database
from database.repositories.department.department_repository import DepartmentRepository
from database.repositories.department.department_employees_repository import (
    DepartmentEmployeesRepository,
)
from database.repositories.entities.employee_repository import EmployeeRepository
from database.repositories.entities.manager_repository import ManagerRepository
from database.repositories.entities.person_repository import PersonRepository
from database.repositories.role.role_permissions_repository import RolePermissionsRepository
from database.repositories.role.role_repository import RoleRepository
from database.repositories.entities.user_repository import UserRepository
from database.repositories.project.project_departments_repository import (
    ProjectDepartmentsRepository,
)
from database.repositories.project.project_repository import ProjectRepository
from database.repositories.project.project_time_entry_repository import (
    ProjectTimeEntryRepository,
)
from api.services.user_service import UserService
from api.services.department_service import DepartmentService
from api.services.external_service import ExternalService
from api.services.project_service import ProjectService
from models.accounts.user import User
from services.currency_service import CurrencyService
from services.weather_service import WeatherService

http_basic = HTTPBasic(auto_error=False)


def get_db_connection():
    try:
        connection = connect_database()
    except (Error, RuntimeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La base de datos no está disponible.",
        ) from error

    try:
        yield connection
    finally:
        connection.close()


def get_role_permissions_repository(
    db_connection=Depends(get_db_connection),
) -> RolePermissionsRepository:
    return RolePermissionsRepository(db_connection)


def get_role_repository(
    db_connection=Depends(get_db_connection),
    role_permissions_repository=Depends(get_role_permissions_repository),
) -> RoleRepository:
    return RoleRepository(db_connection, role_permissions_repository)


def get_user_repository(
    db_connection=Depends(get_db_connection),
    role_repository=Depends(get_role_repository),
) -> UserRepository:
    return UserRepository(db_connection, role_repository)


def get_user_service(
    user_repository=Depends(get_user_repository),
) -> UserService:
    return UserService(user_repository)


def get_current_user(
    credentials: HTTPBasicCredentials | None = Depends(http_basic),
    user_service: UserService = Depends(get_user_service),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales inválidas.",
        headers={"WWW-Authenticate": "Basic"},
    )
    if credentials is None:
        raise unauthorized

    user = user_service.authenticate_user(credentials.username, credentials.password)
    if user is None:
        raise unauthorized
    if not user.is_enabled():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La cuenta está deshabilitada.",
        )
    return user


def get_user_management_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.get_role().have_permission("user_management"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para administrar usuarios.",
        )
    return current_user


def get_weather_service() -> WeatherService:
    return WeatherService()


def get_currency_service() -> CurrencyService:
    return CurrencyService()


def get_external_service(
    weather_service=Depends(get_weather_service),
    currency_service=Depends(get_currency_service),
) -> ExternalService:
    return ExternalService(weather_service, currency_service)


def get_person_repository(
    db_connection=Depends(get_db_connection),
) -> PersonRepository:
    return PersonRepository(db_connection)


def get_employee_repository(
    db_connection=Depends(get_db_connection),
    person_repository=Depends(get_person_repository),
) -> EmployeeRepository:
    return EmployeeRepository(db_connection, person_repository)


def get_department_employees_repository(
    db_connection=Depends(get_db_connection),
) -> DepartmentEmployeesRepository:
    return DepartmentEmployeesRepository(db_connection)


def get_department_repository(
    db_connection=Depends(get_db_connection),
    department_employees_repository=Depends(get_department_employees_repository),
    employee_repository=Depends(get_employee_repository),
) -> DepartmentRepository:
    return DepartmentRepository(
        db_connection,
        department_employees_repository,
        employee_repository,
    )


def get_manager_repository(
    db_connection=Depends(get_db_connection),
    employee_repository=Depends(get_employee_repository),
    department_repository=Depends(get_department_repository),
) -> ManagerRepository:
    return ManagerRepository(
        db_connection,
        employee_repository,
        department_repository,
    )


def get_project_departments_repository(
    db_connection=Depends(get_db_connection),
) -> ProjectDepartmentsRepository:
    return ProjectDepartmentsRepository(db_connection)


def get_project_repository(
    db_connection=Depends(get_db_connection),
    project_departments_repository=Depends(get_project_departments_repository),
) -> ProjectRepository:
    return ProjectRepository(db_connection, project_departments_repository)


def get_project_time_entry_repository(
    db_connection=Depends(get_db_connection),
    project_repository=Depends(get_project_repository),
    employee_repository=Depends(get_employee_repository),
) -> ProjectTimeEntryRepository:
    return ProjectTimeEntryRepository(
        db_connection,
        project_repository,
        employee_repository,
    )


def get_department_service(
    department_repository=Depends(get_department_repository),
    manager_repository=Depends(get_manager_repository),
    employee_repository=Depends(get_employee_repository),
    department_employees_repository=Depends(get_department_employees_repository),
) -> DepartmentService:
    return DepartmentService(
        department_repository,
        manager_repository,
        employee_repository,
        department_employees_repository,
    )


def get_project_service(
    project_repository=Depends(get_project_repository),
    department_repository=Depends(get_department_repository),
    employee_repository=Depends(get_employee_repository),
    project_departments_repository=Depends(get_project_departments_repository),
    time_entry_repository=Depends(get_project_time_entry_repository),
) -> ProjectService:
    return ProjectService(
        project_repository,
        department_repository,
        employee_repository,
        project_departments_repository,
        time_entry_repository,
    )