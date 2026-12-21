from fastapi import APIRouter, Depends, Path, Response, status

from api.dependencies import get_department_service, get_user_management_user
from api.schemas.operations import (
    DepartmentCreateRequest,
    DepartmentCreateResponse,
    DepartmentEmployeeRequest,
    DepartmentManagerRequest,
    DepartmentResponse,
    EmployeeSummaryResponse,
)
from api.services.department_service import DepartmentService
from models.operation.department import Department

router = APIRouter(prefix="/departments", tags=["departments"])


def _department_response(department: Department) -> DepartmentResponse:
    return DepartmentResponse(
        department_id=department.get_department_id(),
        department_name=department.get_department_name(),
        manager_id=department.get_manager_id(),
        employees=[
            EmployeeSummaryResponse(
                employee_id=employee.get_employee_id(),
                first_name=employee.get_first_name(),
                last_name=employee.get_last_name(),
                employee_email=employee.get_email(),
                hire_date=employee.get_hire_date(),
                job_title=employee.get_job_title(),
            )
            for employee in department.get_employees()
        ],
    )


@router.get(
    "/{department_id}",
    response_model=DepartmentResponse,
    dependencies=[Depends(get_user_management_user)],
)
def get_department(
    department_id: int = Path(gt=0),
    department_service: DepartmentService = Depends(get_department_service),
) -> DepartmentResponse:
    return _department_response(department_service.get_department(department_id))


@router.post(
    "",
    response_model=DepartmentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def create_department(
    request: DepartmentCreateRequest,
    department_service: DepartmentService = Depends(get_department_service),
) -> DepartmentCreateResponse:
    department_id = department_service.create_department(
        request.department_name,
        request.manager_id,
    )
    return DepartmentCreateResponse(department_id=department_id)


@router.put(
    "/{department_id}/manager",
    response_model=DepartmentResponse,
    dependencies=[Depends(get_user_management_user)],
)
def assign_department_manager(
    request: DepartmentManagerRequest,
    department_id: int = Path(gt=0),
    department_service: DepartmentService = Depends(get_department_service),
) -> DepartmentResponse:
    department = department_service.assign_manager(
        department_id,
        request.manager_id,
    )
    return _department_response(department)


@router.post(
    "/{department_id}/employees",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def add_department_employee(
    request: DepartmentEmployeeRequest,
    department_id: int = Path(gt=0),
    department_service: DepartmentService = Depends(get_department_service),
) -> Response:
    department_service.add_employee(department_id, request.employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/{department_id}/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def remove_department_employee(
    department_id: int = Path(gt=0),
    employee_id: int = Path(gt=0),
    department_service: DepartmentService = Depends(get_department_service),
) -> Response:
    department_service.remove_employee(department_id, employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
