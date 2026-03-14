from datetime import datetime
from typing import Dict, Any

from .report_generator import ReportGenerator


def generate_landscape_analysis(storage) -> Dict[str, Any]:
    generator = ReportGenerator()
    report = generator.generate_landscape_analysis(storage)
    return {
        "status": "success",
        "report_type": "landscape",
        "title": report.title,
        "generated_at": report.generated_at.isoformat()
    }
