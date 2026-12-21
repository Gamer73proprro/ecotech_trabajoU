from models.staff.employee import Employee

class Department:
    def __init__(self, department_id: int, department_name: str, manager_id: int, employees: list[Employee]):
        self.__department_id = department_id
        self.__department_name = department_name
        self.__manager_id = manager_id
        self.__employees = employees

    def get_department_id(self) -> int:
        return self.__department_id

    def get_department_name(self) -> str:
        return self.__department_name

    def get_manager_id(self) -> int:
        return self.__manager_id

    def get_employees(self) -> list[Employee]:
        return self.__employees