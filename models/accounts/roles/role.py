from models.accounts.roles.permission import Permission

class Role:
    def __init__(self, role_name: str, role_id: int, permissions: list[Permission]):
        self.__name = role_name
        self.__role_id = role_id
        self.__permissions = set(permissions)

    def get_name(self) -> str:
        return self.__name

    def get_role_id(self) -> int:
        return self.__role_id

    def have_permission(self, permission_name: str) -> bool:
        for permission in self.__permissions:
            if permission.get_name() == permission_name:
                return True
        return False
