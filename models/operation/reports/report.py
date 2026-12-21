from abc import ABC, abstractmethod

class Report(ABC):
    def __init__(self, report_name: str, report_data: list[object]):
        self.__report_name = report_name
        self.__report_data = report_data

    @property
    def report_data(self):
        return self.__report_data

    @property
    def report_name(self):
        return self.__report_name

    def get_report_name(self):
        return self.__report_name

    def get_report_data(self):
        return self.__report_data

    @abstractmethod
    def export_report(self, file_format: str) -> bytes:
        pass

    @abstractmethod
    def generate_report(self) -> bytes:
        pass
