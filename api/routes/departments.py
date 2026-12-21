from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from mysql.connector import IntegrityError

from api.dependencies import (
    get_department_employees_repository,
    get_department_repository,
    get_employee_repository,
    get_manager_repository,
    get_user_management_user,
)
from api.schemas.operations import (
    DepartmentCreateRequest,
    DepartmentCreateResponse,
    DepartmentEmployeeRequest,
    DepartmentManagerRequest,
    DepartmentResponse,
    EmployeeSummaryResponse,
)
from database.repositories.department.department_employees_repository import (
    DepartmentEmployeesRepository,
)
from database.repositories.department.department_repository import DepartmentRepository
from database.repositories.entities.employee_repository import EmployeeRepository
from database.repositories.entities.manager_repository import ManagerRepository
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
    department_repository: DepartmentRepository = Depends(get_department_repository),
) -> DepartmentResponse:
    department = department_repository.get_department_by_id(department_id)
    if department is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    return _department_response(department)


@router.post(
    "",
    response_model=DepartmentCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def create_department(
    request: DepartmentCreateRequest,
    department_repository: DepartmentRepository = Depends(get_department_repository),
    manager_repository: ManagerRepository = Depends(get_manager_repository),
) -> DepartmentCreateResponse:
    if manager_repository.get_manager_by_id(request.manager_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el manager.")
    try:
        department_id = department_repository.create_department(
            request.department_name,
            request.manager_id,
        )
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear el departamento por un conflicto de datos.",
        ) from error
    return DepartmentCreateResponse(department_id=department_id)


@router.put(
    "/{department_id}/manager",
    response_model=DepartmentResponse,
    dependencies=[Depends(get_user_management_user)],
)
def assign_department_manager(
    request: DepartmentManagerRequest,
    department_id: int = Path(gt=0),
    department_repository: DepartmentRepository = Depends(get_department_repository),
    manager_repository: ManagerRepository = Depends(get_manager_repository),
) -> DepartmentResponse:
    if department_repository.get_department_by_id(department_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    if manager_repository.get_manager_by_id(request.manager_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el manager.")

    department_repository.assing_manager_to_department(
        department_id,
        request.manager_id,
    )
    department = department_repository.get_department_by_id(department_id)
    if department is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    return _department_response(department)


@router.post(
    "/{department_id}/employees",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def add_department_employee(
    request: DepartmentEmployeeRequest,
    department_id: int = Path(gt=0),
    department_repository: DepartmentRepository = Depends(get_department_repository),
    employee_repository: EmployeeRepository = Depends(get_employee_repository),
    department_employees_repository: DepartmentEmployeesRepository = Depends(
        get_department_employees_repository
    ),
) -> Response:
    if department_repository.get_department_by_id(department_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    if employee_repository.get_employee_by_id(request.employee_id) is None:
        raise HTTPException(status_code=404, detail="No se encontró el empleado.")
    try:
        department_employees_repository.add_employee_to_department(
            department_id,
            request.employee_id,
        )
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El empleado ya está asociado al departamento.",
        ) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/{department_id}/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_user_management_user)],
)
def remove_department_employee(
    department_id: int = Path(gt=0),
    employee_id: int = Path(gt=0),
    department_repository: DepartmentRepository = Depends(get_department_repository),
    department_employees_repository: DepartmentEmployeesRepository = Depends(
        get_department_employees_repository
    ),
) -> Response:
    department = department_repository.get_department_by_id(department_id)
    if department is None:
        raise HTTPException(status_code=404, detail="No se encontró el departamento.")
    if all(
        employee.get_employee_id() != employee_id
        for employee in department.get_employees()
    ):
        raise HTTPException(
            status_code=404,
            detail="El empleado no está asociado al departamento.",
        )

    department_employees_repository.remove_employee_from_department(
        department_id,
        employee_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
