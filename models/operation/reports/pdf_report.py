from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from .report import Report


class PDFReport(Report):
    def __init__(self, report_name: str, report_data: list[object]):
        super().__init__(report_name, report_data)

    def export_report(self, file_format: str) -> bytes:
        normalized_format = file_format.strip().lower().removeprefix(".")
        if normalized_format != "pdf":
            raise ValueError("PDFReport solo puede exportar en formato PDF.")
        return self.generate_report()

    def generate_report(self) -> bytes:
        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            title=self.get_report_name(),
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
        )
        styles = getSampleStyleSheet()
        story = [
            Paragraph(escape(self.get_report_name()), styles["Title"]),
            Spacer(1, 8 * mm),
        ]

        if not self.report_data:
            story.append(Paragraph("Sin datos para mostrar.", styles["BodyText"]))
        else:
            for item in self.report_data:
                if isinstance(item, dict):
                    content = "\n".join(
                        f"{key}: {value}" for key, value in item.items()
                    )
                else:
                    content = str(item)
                story.append(
                    Paragraph(
                        escape(content).replace("\n", "<br/>"),
                        styles["BodyText"],
                    )
                )
                story.append(Spacer(1, 3 * mm))

        document.build(story)
        return buffer.getvalue()