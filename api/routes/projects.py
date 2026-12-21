from fastapi import APIRouter, Depends, Path, Response, status

from api.dependencies import get_current_user, get_project_service, get_user_management_user
from api.schemas.operations import (
    ProjectCreateRequest,
    ProjectCreateResponse,
    ProjectResponse,
    TimeEntryCreateResponse,
    TimeEntryRequest,
    TimeEntryResponse,
)
from api.services.project_service import ProjectService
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


@router.post(
    "/projects",
    response_model=ProjectCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def create_project(
    request: ProjectCreateRequest,
    project_service: ProjectService = Depends(get_project_service),
) -> ProjectCreateResponse:
    project_id = project_service.create_project(
        project_name=request.project_name,
        project_description=request.description,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    return ProjectCreateResponse(project_id=project_id)


@router.get(
    "/projects/{project_id}",
    response_model=ProjectResponse,
    dependencies=[Depends(get_user_management_user)],
)
def get_project(
    project_id: int = Path(gt=0),
    project_service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    project = project_service.get_project(project_id)
    return _project_response(project_id, project)


@router.post(
    "/projects/{project_id}/departments/{department_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def add_project_department(
    project_id: int = Path(gt=0),
    department_id: int = Path(gt=0),
    project_service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    project = project_service.add_department(project_id, department_id)
    return _project_response(project_id, project)


@router.delete(
    "/projects/{project_id}/departments/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def remove_project_department(
    project_id: int = Path(gt=0),
    department_id: int = Path(gt=0),
    project_service: ProjectService = Depends(get_project_service),
) -> Response:
    project_service.remove_department(project_id, department_id)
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
    project_service: ProjectService = Depends(get_project_service),
) -> TimeEntryCreateResponse:
    project_service.create_time_entry(
        project_id=project_id,
        current_user=current_user,
        minutes_worked=request.minutes_worked,
        work_date=request.work_date,
        description=request.description,
    )
    return TimeEntryCreateResponse(
        project_id=project_id,
        employee_id=current_user.get_employee_id(),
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
    project_service: ProjectService = Depends(get_project_service),
) -> list[TimeEntryResponse]:
    return [
        _time_entry_response(entry)
        for entry in project_service.get_project_time_entries(project_id)
    ]


@router.get(
    "/projects/{project_id}/employees/{employee_id}/time-entries",
    response_model=list[TimeEntryResponse],
    dependencies=[Depends(get_user_management_user)],
)
def get_project_employee_time_entries(
    project_id: int = Path(gt=0),
    employee_id: int = Path(gt=0),
    project_service: ProjectService = Depends(get_project_service),
) -> list[TimeEntryResponse]:
    return [
        _time_entry_response(entry)
        for entry in project_service.get_employee_time_entries(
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
    project_service: ProjectService = Depends(get_project_service),
) -> TimeEntryResponse:
    entry = project_service.update_time_entry(
        project_id=project_id,
        time_entry_id=time_entry_id,
        current_user=current_user,
        minutes_worked=request.minutes_worked,
        work_date=request.work_date,
        description=request.description,
    )
    return _time_entry_response(entry)


@router.delete(
    "/projects/{project_id}/time-entries/{time_entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_time_entry(
    project_id: int = Path(gt=0),
    time_entry_id: int = Path(gt=0),
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
) -> Response:
    project_service.delete_time_entry(project_id, time_entry_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/users/me/time-entries",
    response_model=list[TimeEntryResponse],
)
def get_my_time_entries(
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
) -> list[TimeEntryResponse]:
    return [
        _time_entry_response(entry)
        for entry in project_service.get_my_time_entries(current_user)
    ]
