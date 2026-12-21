class Permission:
    def __init__(self, permission_id: int, permission_name: str):
        self.__id = permission_id
        self.__name = permission_name

    def get_id(self) -> int:
        return self.__id

    def get_name(self) -> str:
        return self.__name