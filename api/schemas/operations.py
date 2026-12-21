from datetime import date

from pydantic import BaseModel, Field, field_validator, model_validator

from utils.input_validator import InputValidator


class DepartmentCreateRequest(BaseModel):
    department_name: str = Field(min_length=1, max_length=255)
    manager_id: int = Field(gt=0, strict=True)

    @field_validator("department_name")
    @classmethod
    def normalize_department_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El nombre del departamento no puede estar vacío.")
        return cleaned


class DepartmentCreateResponse(BaseModel):
    department_id: int


class DepartmentManagerRequest(BaseModel):
    manager_id: int = Field(gt=0, strict=True)


class DepartmentEmployeeRequest(BaseModel):
    employee_id: int = Field(gt=0, strict=True)


class EmployeeSummaryResponse(BaseModel):
    employee_id: int
    first_name: str
    last_name: str
    employee_email: str
    hire_date: str
    job_title: str


class DepartmentResponse(BaseModel):
    department_id: int
    department_name: str
    manager_id: int
    employees: list[EmployeeSummaryResponse]


class ProjectResponse(BaseModel):
    project_id: int
    project_name: str
    description: str
    department_ids: list[int]


class ProjectCreateRequest(BaseModel):
    project_name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    start_date: date
    end_date: date

    @field_validator("project_name", "description")
    @classmethod
    def normalize_project_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El nombre y la descripción del proyecto son obligatorios.")
        return cleaned

    @model_validator(mode="after")
    def validate_project_dates(self) -> "ProjectCreateRequest":
        if self.end_date < self.start_date:
            raise ValueError(
                "La fecha de término no puede ser anterior a la fecha de inicio."
            )
        return self


class ProjectCreateResponse(BaseModel):
    project_id: int


class TimeEntryRequest(BaseModel):
    work_date: date
    minutes_worked: int = Field(
        strict=True,
        description="Duración trabajada en minutos (mínimo 30, máximo 720).",
    )
    description: str | None = Field(default=None, max_length=500)

    @field_validator("minutes_worked")
    @classmethod
    def validate_work_time(cls, value: int) -> int:
        InputValidator.validate_work_time(value)
        return value


class TimeEntryResponse(BaseModel):
    time_entry_id: int
    project_id: int
    employee_id: int
    work_date: date
    minutes_worked: int
    description: str | None


class TimeEntryCreateResponse(BaseModel):
    project_id: int
    employee_id: int
    work_date: date
    minutes_worked: int
    description: str | None
