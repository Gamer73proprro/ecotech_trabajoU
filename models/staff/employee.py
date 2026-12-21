from models.staff.person import Person

class Employee(Person):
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
    ):
        super().__init__(first_name, last_name)
        self.__employee_id = employee_id
        self.__employee_email = employee_email
        self.__hire_date = hire_date
        self.__job_title = job_title
        self.__salary_encrypted = salary_encrypted
        self.__salary_currency_encrypted = salary_currency_encrypted

    def get_employee_id(self) -> int:
        return self.__employee_id

    def get_email(self) -> str:
        return self.__employee_email

    def get_hire_date(self) -> str:
        return self.__hire_date

    def get_job_title(self) -> str:
        return self.__job_title

    def get_salary_encrypted(self) -> str:
        return self.__salary_encrypted

    def get_salary_currency_encrypted(self) -> str:
        return self.__salary_currency_encrypted