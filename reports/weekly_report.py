from datetime import datetime
from typing import Dict, Any

from .report_generator import ReportGenerator


def generate_weekly_report(storage) -> Dict[str, Any]:
    generator = ReportGenerator()
    report = generator.generate_weekly_report(storage)
    return {
        "status": "success",
        "report_type": "weekly_report",
        "title": report.title,
        "generated_at": report.generated_at.isoformat()
    }
