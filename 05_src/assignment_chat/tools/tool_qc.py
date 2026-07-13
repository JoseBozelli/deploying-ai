"""LangChain tool exposing OmiQC report analysis."""

from langchain.tools import tool

from assignment_chat.services.qc_report_service import QCReportService

_qc_report_service = QCReportService()


@tool
def analyze_qc_report(report_directory: str) -> dict:
    """Analyze an exported OmiQC report and return a structured quality summary.
    report_directory should point to a folder containing the exported OmiQC
    CSV files. Use this when the user asks about the quality of a specific dataset.
    """
    summary = _qc_report_service.analyze(report_directory)
    return {
        "tiers": {name: vars(counts) for name, counts in summary["tiers"].items()},
        "reproducibility": summary["reproducibility"],
        "configuration": summary["configuration"],
        "attention_items": summary["attention_items"],
    }