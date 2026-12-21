class Project:
    def __init__(self, project_name: str, project_description: str, departments_assigned_ids: list[int]):
        self.__project_name = project_name
        self.__project_description = project_description
        self.__departments_assigned_ids = departments_assigned_ids

    def get_project_name(self) -> str:
        return self.__project_name

    def get_project_description(self) -> str:
        return self.__project_description

    def get_departments_assigned_ids(self) -> list[int]:
        return self.__departments_assigned_ids