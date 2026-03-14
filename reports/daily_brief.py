from datetime import datetime
from typing import Dict, Any

from .report_generator import ReportGenerator


def generate_daily_brief(storage) -> Dict[str, Any]:
    generator = ReportGenerator()
    report = generator.generate_daily_brief(storage)
    return {
        "status": "success",
        "report_type": "daily_brief",
        "title": report.title,
        "generated_at": report.generated_at.isoformat()
    }
