from models.accounts.roles.role import Role

class User:
    def __init__(self, username : str, role : Role, email: str, employee_id : int, account_enabled : bool = True):
        self.__employee_id = employee_id
        self.__username = username
        self.__email = email
        self.__role = role
        self.__enabled = account_enabled

    def get_username(self) -> str:
        return self.__username

    def get_email(self) -> str:
        return self.__email

    def get_employee_id(self) -> int:
        return self.__employee_id

    def get_role(self) -> Role:
        return self.__role

    def is_enabled(self) -> bool:
        return self.__enabled