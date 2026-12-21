class DepartmentEmployeesRepository:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def add_employee_to_department(self, department_id: int, employee_id: int) -> None:
        cursor = self.db_connection.cursor()
        query = "INSERT INTO department_employees (department_id, employee_id) VALUES (%s, %s)"
        cursor.execute(query, (department_id, employee_id))
        self.db_connection.commit()

    def add_list_of_employees_to_department(self, department_id: int, employee_ids: list[int]) -> None:
        cursor = self.db_connection.cursor()
        query = "INSERT INTO department_employees (department_id, employee_id) VALUES (%s, %s)"
        for employee_id in employee_ids:
            cursor.execute(query, (department_id, employee_id))
        self.db_connection.commit()

    def remove_employee_from_department(self, department_id: int, employee_id: int) -> None:
        cursor = self.db_connection.cursor()
        query = "DELETE FROM department_employees WHERE department_id = %s AND employee_id = %s"
        cursor.execute(query, (department_id, employee_id))
        self.db_connection.commit()

    def remove_list_of_employees_from_department(self, department_id: int, employee_ids: list[int]) -> None:
        cursor = self.db_connection.cursor()
        query = "DELETE FROM department_employees WHERE department_id = %s AND employee_id = %s"
        for employee_id in employee_ids:
            cursor.execute(query, (department_id, employee_id))
        self.db_connection.commit()

    def get_employees_by_department_id(self, department_id: int) -> list[int]:
        cursor = self.db_connection.cursor()
        query = "SELECT employee_id FROM department_employees WHERE department_id = %s"
        cursor.execute(query, (department_id,))
        results = cursor.fetchall()
        cursor.close()

        return [row[0] for row in results]