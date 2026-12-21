from mysql.connector import Error

from database.repositories.entities.person_repository import PersonRepository
from models.staff.employee import Employee


class EmployeeRepository:
    def __init__(self, db_connection, person_repository: PersonRepository):
        self.db_connection = db_connection
        self.person_repository = person_repository

    def _build_employee(self, row) -> Employee:
        person = self.person_repository.get_person_by_id(row[1])
        if person is None:
            raise RuntimeError("El empleado referencia una persona inexistente.")

        return Employee(
            employee_id=row[0],
            first_name=person.get_first_name(),
            last_name=person.get_last_name(),
            employee_email=row[2],
            hire_date=row[3],
            job_title=row[4],
            salary_currency_encrypted=row[5],
            salary_encrypted=row[6],
        )

    def get_employee_by_email(self, employee_email: str) -> Employee | None:
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                """
                SELECT id, person_id, employee_email, hire_date, job_title,
                       salary_currency_encrypted, salary_encrypted
                FROM employee
                WHERE employee_email = %s
                """,
                (employee_email,),
            )
            result = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        return self._build_employee(result) if result else None

    def get_employee_by_id(self, employee_id: int) -> Employee | None:
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                """
                SELECT id, person_id, employee_email, hire_date, job_title,
                       salary_currency_encrypted, salary_encrypted
                FROM employee
                WHERE id = %s
                """,
                (employee_id,),
            )
            result = cursor.fetchone()
        except Error:
            raise
        finally:
            cursor.close()

        return self._build_employee(result) if result else None

    def create_employee(
        self,
        person_id: int,
        employee_email: str,
        hire_date: str,
        job_title: str,
        salary_encrypted: str,
        salary_currency_encrypted: str,
    ) -> int:
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO employee
                    (person_id, employee_email, hire_date, job_title,
                     salary_currency_encrypted, salary_encrypted)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    person_id,
                    employee_email.strip(),
                    hire_date.strip(),
                    job_title.strip(),
                    salary_currency_encrypted.strip(),
                    salary_encrypted.strip(),
                ),
            )
            self.db_connection.commit()
            return cursor.lastrowid
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()

    def update_employee(
        self,
        employee_id: int,
        employee_email: str,
        hire_date: str,
        job_title: str,
        salary_encrypted: str,
        salary_currency_encrypted: str,
    ) -> None:
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                """
                UPDATE employee
                SET employee_email = %s, hire_date = %s, job_title = %s,
                    salary_currency_encrypted = %s, salary_encrypted = %s
                WHERE id = %s
                """,
                (
                    employee_email.strip(),
                    hire_date.strip(),
                    job_title.strip(),
                    salary_currency_encrypted.strip(),
                    salary_encrypted.strip(),
                    employee_id,
                ),
            )
            self.db_connection.commit()
        except Error:
            self.db_connection.rollback()
            raise
        finally:
            cursor.close()
