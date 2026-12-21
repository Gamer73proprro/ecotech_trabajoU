from models.staff.employee import Employee

class Manager(Employee):
    def __init__(
        self,
        employee_id: int,
        first_name: str,
        last_name: str,
        employee_email: str,
        hire_date: str,
        job_title: str,
        salary_encrypted: str,
        salary_currency_encrypted: str,
        manager_id: int,
        departments_managed_id: list[int],
    ):
        super().__init__(
            employee_id,
            first_name,
            last_name,
            employee_email,
            hire_date,
            job_title,
            salary_encrypted,
            salary_currency_encrypted,
        )
        self.__manager_id = manager_id
        self.__departments_managed_id = departments_managed_id

    def get_manager_id(self) -> int:
        return self.__manager_id

    def get_departments_managed_id(self) -> list[int]:
        return self.__departments_managed_id