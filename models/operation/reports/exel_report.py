from collections.abc import Mapping
from datetime import date, datetime
from io import BytesIO
import json
from typing import TypeAlias

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from .report import Report


ExcelCellValue: TypeAlias = str | int | float | bool | date | datetime | None


class ExelReport(Report):
    def __init__(self, report_name: str, report_data: list[object]):
        super().__init__(report_name, report_data)

    @staticmethod
    def _json_safe(value: object) -> object:
        if value is None or isinstance(value, (bool, int, float, str)):
            return value
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        if isinstance(value, Mapping):
            return {
                str(key): ExelReport._json_safe(item)
                for key, item in value.items()
            }
        if isinstance(value, (list, tuple, set)):
            return [ExelReport._json_safe(item) for item in value]

        attributes = getattr(value, "__dict__", None)
        if attributes:
            return {
                name.rsplit("__", 1)[-1].lstrip("_"): ExelReport._json_safe(item)
                for name, item in attributes.items()
                if not name.startswith("__")
            }
        return str(value)

    @staticmethod
    def _excel_value(value: object) -> ExcelCellValue:
        if value is None or isinstance(value, (bool, int, float, date, datetime)):
            return value
        if isinstance(value, str):
            return f"'{value}" if value.startswith(("=", "+", "-", "@")) else value
        value = json.dumps(ExelReport._json_safe(value), ensure_ascii=False)
        return f"'{value}" if value.startswith(("=", "+", "-", "@")) else value

    def _row_for_item(self, item: object) -> dict[str, ExcelCellValue]:
        if isinstance(item, Mapping):
            return {
                str(key): self._excel_value(value)
                for key, value in item.items()
            }

        attributes = getattr(item, "__dict__", None)
        if attributes:
            return {
                name.rsplit("__", 1)[-1].lstrip("_"): self._excel_value(value)
                for name, value in attributes.items()
                if not name.startswith("__")
            }

        return {"value": self._excel_value(item)}

    def export_report(self, file_format: str) -> bytes:
        normalized_format = file_format.strip().lower().removeprefix(".")
        if normalized_format != "xlsx":
            raise ValueError("ExelReport solo puede exportar en formato XLSX.")
        return self.generate_report()

    def generate_report(self) -> bytes:
        workbook = Workbook()
        worksheet = workbook.active
        if worksheet is None:
            raise RuntimeError("No se pudo crear la hoja del reporte.")

        title = str(self.get_report_name())
        worksheet.title = (
            "".join("_" if character in r"\/?*:[]" else character for character in title)
            .strip("'")[:31]
            or "Report"
        )

        rows = [self._row_for_item(item) for item in self.report_data]
        headers = list(dict.fromkeys(key for row in rows for key in row))
        if not headers:
            headers = ["value"]
            rows = [{"value": "No data to display"}]

        worksheet.cell(row=1, column=1, value=self._excel_value(title))
        worksheet.cell(row=1, column=1).font = Font(bold=True, size=14)
        worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))

        for column, header in enumerate(headers, start=1):
            cell = worksheet.cell(row=2, column=column, value=self._excel_value(header))
            cell.font = Font(bold=True)

        for row_number, row in enumerate(rows, start=3):
            for column, header in enumerate(headers, start=1):
                worksheet.cell(
                    row=row_number,
                    column=column,
                    value=row.get(header),
                )

        worksheet.freeze_panes = "A3"
        if rows:
            worksheet.auto_filter.ref = (
                f"A2:{get_column_letter(len(headers))}"
                f"{len(rows) + 2}"
            )

        for column_number in range(1, len(headers) + 1):
            column_letter = get_column_letter(column_number)
            width = max(
                (
                    len(str(worksheet.cell(row=row_number, column=column_number).value))
                    for row_number in range(2, len(rows) + 3)
                    if worksheet.cell(row=row_number, column=column_number).value is not None
                ),
                default=0,
            )
            if column_number == 1:
                width = max(width, len(title))
            worksheet.column_dimensions[column_letter].width = min(width + 2, 50)

        output = BytesIO()
        workbook.save(output)
        return output.getvalue()