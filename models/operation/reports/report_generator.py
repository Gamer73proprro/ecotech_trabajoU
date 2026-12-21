from pathlib import Path

from .exel_report import ExelReport
from .pdf_report import PDFReport
from .report import Report


class ReportGenerator:
    def __init__(self, report_name: str, report_data: list[object]):
        self._report_name = report_name
        self._report_data = report_data

    def generate_report(self, file_format: str) -> bytes:
        normalized_format = file_format.strip().lower().removeprefix(".")
        report_types: dict[str, type[Report]] = {
            "pdf": PDFReport,
            "xlsx": ExelReport,
        }
        report_type = report_types.get(normalized_format)
        if report_type is None:
            raise ValueError(
                f"Formato de reporte no soportado: {file_format!r}. "
                "Los formatos disponibles son PDF y XLSX."
            )

        report = report_type(self._report_name, self._report_data)
        return report.export_report(normalized_format)

    def export_report(self, file_format: str, output_path: str | Path) -> Path:
        path = Path(output_path)
        path.write_bytes(self.generate_report(file_format))
        return path
