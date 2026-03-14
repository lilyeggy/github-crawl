from typing import List, Optional, Dict, Any
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from data.db_manager import DatabaseManager
from data.models import Project, Trend, Company, Insight, Report
from config import settings


class Storage:
    def __init__(self):
        self.db = DatabaseManager()

    def save_project(self, project: Project) -> int:
        return self.db.insert_project(project)

    def get_projects(self, limit: int = 100, source: Optional[str] = None) -> List[Project]:
        return self.db.get_projects(limit, source)

    def save_trend(self, trend: Trend) -> int:
        return self.db.insert_trend(trend)

    def get_trends(self, limit: int = 50, category: Optional[str] = None) -> List[Trend]:
        return self.db.get_trends(limit, category)

    def save_company(self, company: Company) -> int:
        return self.db.insert_company(company)

    def get_companies(self, limit: int = 100) -> List[Company]:
        return self.db.get_companies(limit)

    def save_insight(self, insight: Insight) -> int:
        return self.db.insert_insight(insight)

    def get_insights(self, limit: int = 50, category: Optional[str] = None) -> List[Insight]:
        return self.db.get_insights(limit, category)

    def save_report(self, report: Report) -> int:
        return self.db.insert_report(report)

    def get_reports(self, limit: int = 10, report_type: Optional[str] = None) -> List[Report]:
        return self.db.get_reports(limit, report_type)

    def is_duplicate(self, content_hash: str) -> bool:
        return self.db.check_content_hash(content_hash)

    def mark_as_seen(self, content_hash: str, source: str):
        self.db.add_content_hash(content_hash, source)

    def get_trending_projects(self, days: int = 7, limit: int = 20) -> List[Project]:
        return self.db.get_trending_projects(days, limit)

    def get_recent_insights(self, days: int = 7) -> List[Insight]:
        return self.db.get_recent_insights(days)
