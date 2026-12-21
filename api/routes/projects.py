from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from mysql.connector import IntegrityError

from api.dependencies import (
    get_current_user,
    get_department_repository,
    get_employee_repository,
    get_project_departments_repository,
    get_project_repository,
    get_project_time_entry_repository,
    get_user_management_user,
)
from api.schemas.operations import (
    ProjectCreateRequest,
    ProjectCreateResponse,
    ProjectResponse,
    TimeEntryCreateResponse,
    TimeEntryRequest,
    TimeEntryResponse,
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

router = APIRouter(tags=["projects and time entries"])


def _project_response(project_id: int, project: Project) -> ProjectResponse:
    return ProjectResponse(
        project_id=project_id,
        project_name=project.get_project_name(),
        description=project.get_project_description(),
        department_ids=project.get_departments_assigned_ids(),
    )


def _time_entry_response(entry: ProjectTimeEntry) -> TimeEntryResponse:
    return TimeEntryResponse(
        time_entry_id=entry.get_time_entry_id(),
        project_id=entry.get_project_id(),
        employee_id=entry.get_employee_id(),
        work_date=entry.get_work_date(),
        minutes_worked=entry.get_minutes_worked(),
        description=entry.get_description(),
    )


def _get_project_or_404(
    project_id: int,
    project_repository: ProjectRepository,
) -> Project:
    project = project_repository.get_project_by_id(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="No se encontró el proyecto.")
    return project


def _get_project_time_entry_or_404(
    project_id: int,
    time_entry_id: int,
    project_repository: ProjectRepository,
    time_entry_repository: ProjectTimeEntryRepository,
) -> ProjectTimeEntry:
    _get_project_or_404(project_id, project_repository)
    entry = next(
        (
            entry
            for entry in time_entry_repository.get_all_time_entries_for_project(
                project_id
            )
            if entry.get_time_entry_id() == time_entry_id
        ),
        None,
    )
    if entry is None:
        raise HTTPException(status_code=404, detail="No se encontró el registro de tiempo.")
    return entry


def _require_time_entry_access(entry: ProjectTimeEntry, current_user: User) -> None:
    if (
        entry.get_employee_id() != current_user.get_employee_id()
        and not current_user.get_role().have_permission("user_management")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para modificar este registro de tiempo.",
        )


@router.post(
    "/projects",
    response_model=ProjectCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def create_project(
    request: ProjectCreateRequest,
    project_repository: ProjectRepository = Depends(get_project_repository),
) -> ProjectCreateResponse:
    try:
        project_id = project_repository.create_project(
            project_name=request.project_name,
            project_description=request.description,
            start_date=request.start_date,
            end_date=request.end_date,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error
    return ProjectCreateResponse(project_id=project_id)


@router.get(
    "/projects/{project_id}",
    response_model=ProjectResponse,
    dependencies=[Depends(get_user_management_user)],
)
def get_project(
    project_id: int = Path(gt=0),
    project_repository: ProjectRepository = Depends(get_project_repository),
) -> ProjectResponse:
    return _project_response(
        project_id,
        _get_project_or_404(project_id, project_repository),
    )


@router.post(
    "/projects/{project_id}/departments/{department_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def add_project_department(
    project_id: int = Path(gt=0),
    department_id: int = Path(gt=0),
    project_repository: ProjectRepository = Depends(get_project_repository),
    department_repository: DepartmentRepository = Depends(get_department_repository),
    project_departments_repository: ProjectDepartmentsRepository = Depends(
        get_project_departments_repository
    ),
) -> ProjectResponse:
    _get_project_or_404(project_id, project_repository)
    if department_repository.get_department_by_id(department_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    try:
        project_departments_repository.add_department_to_project(
            project_id,
            department_id,
        )
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El departamento ya está asociado al proyecto.",
        ) from error
    project = _get_project_or_404(project_id, project_repository)
    return _project_response(project_id, project)


@router.delete(
    "/projects/{project_id}/departments/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def remove_project_department(
    project_id: int = Path(gt=0),
    department_id: int = Path(gt=0),
    project_repository: ProjectRepository = Depends(get_project_repository),
    project_departments_repository: ProjectDepartmentsRepository = Depends(
        get_project_departments_repository
    ),
) -> Response:
    project = _get_project_or_404(project_id, project_repository)
    if department_id not in project.get_departments_assigned_ids():
        raise HTTPException(
            status_code=404,
            detail="El departamento no está asociado al proyecto.",
        )
    project_departments_repository.remove_department_from_project(
        project_id,
        department_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/projects/{project_id}/time-entries",
    response_model=TimeEntryCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_time_entry(
    request: TimeEntryRequest,
    project_id: int = Path(gt=0),
    current_user: User = Depends(get_current_user),
    project_repository: ProjectRepository = Depends(get_project_repository),
    employee_repository: EmployeeRepository = Depends(get_employee_repository),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> TimeEntryCreateResponse:
    _get_project_or_404(project_id, project_repository)
    employee_id = current_user.get_employee_id()
    if employee_repository.get_employee_by_id(employee_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el empleado.")

    time_entry_repository.add_time_entry_to_project(
        project_id=project_id,
        employee_id=employee_id,
        minutes_worked=request.minutes_worked,
        work_date=request.work_date,
        description=request.description,
    )
    return TimeEntryCreateResponse(
        project_id=project_id,
        employee_id=employee_id,
        work_date=request.work_date,
        minutes_worked=request.minutes_worked,
        description=request.description,
    )


@router.get(
    "/projects/{project_id}/time-entries",
    response_model=list[TimeEntryResponse],
    dependencies=[Depends(get_user_management_user)],
)
def get_project_time_entries(
    project_id: int = Path(gt=0),
    project_repository: ProjectRepository = Depends(get_project_repository),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> list[TimeEntryResponse]:
    _get_project_or_404(project_id, project_repository)
    return [
        _time_entry_response(entry)
        for entry in time_entry_repository.get_all_time_entries_for_project(
            project_id
        )
    ]


@router.get(
    "/projects/{project_id}/employees/{employee_id}/time-entries",
    response_model=list[TimeEntryResponse],
    dependencies=[Depends(get_user_management_user)],
)
def get_project_employee_time_entries(
    project_id: int = Path(gt=0),
    employee_id: int = Path(gt=0),
    project_repository: ProjectRepository = Depends(get_project_repository),
    employee_repository: EmployeeRepository = Depends(get_employee_repository),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> list[TimeEntryResponse]:
    _get_project_or_404(project_id, project_repository)
    if employee_repository.get_employee_by_id(employee_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el empleado.")
    return [
        _time_entry_response(entry)
        for entry in time_entry_repository.get_all_time_entries_for_project_and_employee(
            project_id,
            employee_id,
        )
    ]


@router.put(
    "/projects/{project_id}/time-entries/{time_entry_id}",
    response_model=TimeEntryResponse,
)
def update_project_time_entry(
    request: TimeEntryRequest,
    project_id: int = Path(gt=0),
    time_entry_id: int = Path(gt=0),
    current_user: User = Depends(get_current_user),
    project_repository: ProjectRepository = Depends(get_project_repository),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> TimeEntryResponse:
    entry = _get_project_time_entry_or_404(
        project_id,
        time_entry_id,
        project_repository,
        time_entry_repository,
    )
    _require_time_entry_access(entry, current_user)
    if not time_entry_repository.update_time_entry(
        time_entry_id=time_entry_id,
        minutes_worked=request.minutes_worked,
        work_date=request.work_date,
        description=request.description,
    ):
        raise HTTPException(status_code=404, detail="No se encontró el registro de tiempo.")

    return TimeEntryResponse(
        time_entry_id=time_entry_id,
        project_id=project_id,
        employee_id=entry.get_employee_id(),
        work_date=request.work_date,
        minutes_worked=request.minutes_worked,
        description=request.description,
    )


@router.delete(
    "/projects/{project_id}/time-entries/{time_entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_time_entry(
    project_id: int = Path(gt=0),
    time_entry_id: int = Path(gt=0),
    current_user: User = Depends(get_current_user),
    project_repository: ProjectRepository = Depends(get_project_repository),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> Response:
    entry = _get_project_time_entry_or_404(
        project_id,
        time_entry_id,
        project_repository,
        time_entry_repository,
    )
    _require_time_entry_access(entry, current_user)
    if not time_entry_repository.remove_time_entry_from_project(time_entry_id):
        raise HTTPException(status_code=404, detail="No se encontró el registro de tiempo.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/users/me/time-entries",
    response_model=list[TimeEntryResponse],
)
def get_my_time_entries(
    current_user: User = Depends(get_current_user),
    time_entry_repository: ProjectTimeEntryRepository = Depends(
        get_project_time_entry_repository
    ),
) -> list[TimeEntryResponse]:
    return [
        _time_entry_response(entry)
        for entry in time_entry_repository.get_all_time_entries_for_employee(
            current_user.get_employee_id()
        )
    ]
