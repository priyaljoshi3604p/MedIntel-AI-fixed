"""PDF text extraction (for uploaded reports) and PDF report generation
(for the final analysis report the app produces)."""
import os
from datetime import datetime

from utils.logger import get_logger

logger = get_logger(__name__)


def extract_text(pdf_path: str) -> str:
    """Extract plain text from an uploaded PDF (e.g. a lab report)."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return "PDF text extraction requires the 'pypdf' package (see requirements.txt)."

    try:
        reader = PdfReader(pdf_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
        return text or "No extractable text found in this PDF (it may be a scanned image)."
    except Exception as e:
        logger.error("Failed to read PDF %s: %s", pdf_path, e)
        return f"Could not read PDF: {e}"


def generate_report_pdf(report: dict, output_path: str) -> str:
    """Render a structured analysis report as a downloadable PDF.
    Returns the output_path on success. Falls back to a .txt file if the
    'reportlab' package is not installed.
    """
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem,
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
    except ImportError:
        return _generate_report_txt(report, output_path)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleX", parent=styles["Title"], textColor=colors.HexColor("#1f5f8b"))
    heading_style = ParagraphStyle("HeadingX", parent=styles["Heading2"], spaceBefore=14)
    body_style = styles["BodyText"]

    doc = SimpleDocTemplate(output_path, pagesize=LETTER,
                             topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    story = [
        Paragraph("MedIntel-AI Analysis Report", title_style),
        Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", body_style),
        Paragraph(f"Report ID: {report.get('report_id', 'n/a')}", body_style),
        Paragraph(f"Triage Level: {report.get('triage_level', 'n/a')}", body_style),
        Spacer(1, 0.2 * inch),
        Paragraph("Summary", heading_style),
        Paragraph(report.get("summary", "") or "-", body_style),
        Paragraph("Findings", heading_style),
    ]
    findings = report.get("findings") or ["-"]
    story.append(ListFlowable([ListItem(Paragraph(f, body_style)) for f in findings], bulletType="bullet"))
    story.append(Paragraph("Recommendations", heading_style))
    recs = report.get("recommendations") or ["-"]
    story.append(ListFlowable([ListItem(Paragraph(r, body_style)) for r in recs], bulletType="bullet"))
    story.append(Paragraph("Explanation", heading_style))
    story.append(Paragraph(report.get("explanation", "") or "-", body_style))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(report.get("disclaimer", ""), styles["Italic"]))

    doc.build(story)
    return output_path


def _generate_report_txt(report: dict, output_path: str) -> str:
    """Fallback when reportlab isn't installed - still gives the user a file."""
    output_path = os.path.splitext(output_path)[0] + ".txt"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    lines = [
        "MedIntel-AI Analysis Report",
        f"Report ID: {report.get('report_id', 'n/a')}",
        f"Triage Level: {report.get('triage_level', 'n/a')}",
        "",
        "Summary:", report.get("summary", "") or "-", "",
        "Findings:", *[f"- {f}" for f in (report.get("findings") or ["-"])], "",
        "Recommendations:", *[f"- {r}" for r in (report.get("recommendations") or ["-"])], "",
        "Explanation:", report.get("explanation", "") or "-", "",
        report.get("disclaimer", ""),
    ]
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return output_path
