import sys
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from data.models import Project, Trend, Company, Insight, Report


class DatabaseManager:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(str(self.db_path))

    def _init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                url TEXT UNIQUE,
                source TEXT,
                stars INTEGER DEFAULT 0,
                description TEXT,
                topics TEXT,
                language TEXT,
                author TEXT,
                discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                signals TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                intensity REAL DEFAULT 0.0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source TEXT,
                news TEXT,
                products TEXT,
                funding TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS insights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                category TEXT,
                confidence REAL DEFAULT 0.0,
                related_projects TEXT,
                related_trends TEXT,
                related_companies TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS content_hash (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_hash TEXT UNIQUE,
                source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def insert_project(self, project: Project) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO projects 
            (name, url, source, stars, description, topics, language, author, discovered_at, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project.name, project.url, project.source, project.stars,
            project.description, json.dumps(project.topics), project.language,
            project.author, project.discovered_at, project.last_updated
        ))
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return project_id

    def get_projects(self, limit: int = 100, source: Optional[str] = None) -> List[Project]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if source:
            cursor.execute("SELECT * FROM projects WHERE source = ? ORDER BY stars DESC LIMIT ?", (source, limit))
        else:
            cursor.execute("SELECT * FROM projects ORDER BY stars DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_project(row) for row in rows]

    def _row_to_project(self, row) -> Project:
        topics_data = row[6]
        try:
            topics = json.loads(topics_data) if topics_data else []
        except:
            topics = []
        return Project(
            id=row[0], name=row[1], url=row[2], source=row[3],
            stars=row[4] or 0, description=row[5] or "", topics=topics,
            language=row[7] or "", author=row[8] or "",
            discovered_at=datetime.fromisoformat(row[9]) if row[9] else None,
            last_updated=datetime.fromisoformat(row[10]) if row[10] else None
        )

    def insert_trend(self, trend: Trend) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO trends 
            (name, category, signals, first_seen, last_seen, intensity)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            trend.name, trend.category, json.dumps(trend.signals),
            trend.first_seen, trend.last_seen, trend.intensity
        ))
        trend_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return trend_id

    def get_trends(self, limit: int = 50, category: Optional[str] = None) -> List[Trend]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if category:
            cursor.execute("SELECT * FROM trends WHERE category = ? ORDER BY intensity DESC LIMIT ?", (category, limit))
        else:
            cursor.execute("SELECT * FROM trends ORDER BY intensity DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_trend(row) for row in rows]

    def _row_to_trend(self, row) -> Trend:
        return Trend(
            id=row[0], name=row[1], category=row[2],
            signals=json.loads(row[3]) if row[3] else {},
            first_seen=datetime.fromisoformat(row[4]) if row[4] else None,
            last_seen=datetime.fromisoformat(row[5]) if row[5] else None,
            intensity=row[6]
        )

    def insert_company(self, company: Company) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO companies 
            (name, source, news, products, funding, last_updated)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            company.name, company.source, json.dumps(company.news),
            json.dumps(company.products), json.dumps(company.funding),
            company.last_updated
        ))
        company_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return company_id

    def get_companies(self, limit: int = 100) -> List[Company]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM companies ORDER BY last_updated DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_company(row) for row in rows]

    def _row_to_company(self, row) -> Company:
        return Company(
            id=row[0], name=row[1], source=row[2],
            news=json.loads(row[3]) if row[3] else [],
            products=json.loads(row[4]) if row[4] else [],
            funding=json.loads(row[5]) if row[5] else [],
            last_updated=datetime.fromisoformat(row[6]) if row[6] else None
        )

    def insert_insight(self, insight: Insight) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO insights 
            (title, content, category, confidence, related_projects, related_trends, related_companies, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            insight.title, insight.content, insight.category, insight.confidence,
            json.dumps(insight.related_projects), json.dumps(insight.related_trends),
            json.dumps(insight.related_companies), insight.created_at
        ))
        insight_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return insight_id

    def get_insights(self, limit: int = 50, category: Optional[str] = None) -> List[Insight]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if category:
            cursor.execute("SELECT * FROM insights WHERE category = ? ORDER BY confidence DESC LIMIT ?", (category, limit))
        else:
            cursor.execute("SELECT * FROM insights ORDER BY confidence DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_insight(row) for row in rows]

    def _row_to_insight(self, row) -> Insight:
        return Insight(
            id=row[0], title=row[1], content=row[2], category=row[3],
            confidence=row[4],
            related_projects=json.loads(row[5]) if row[5] else [],
            related_trends=json.loads(row[6]) if row[6] else [],
            related_companies=json.loads(row[7]) if row[7] else [],
            created_at=datetime.fromisoformat(row[8]) if row[8] else None
        )

    def insert_report(self, report: Report) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO reports (type, title, content, generated_at)
            VALUES (?, ?, ?, ?)
        """, (report.type, report.title, report.content, report.generated_at))
        report_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return report_id

    def get_reports(self, limit: int = 10, report_type: Optional[str] = None) -> List[Report]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if report_type:
            cursor.execute("SELECT * FROM reports WHERE type = ? ORDER BY generated_at DESC LIMIT ?", (report_type, limit))
        else:
            cursor.execute("SELECT * FROM reports ORDER BY generated_at DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_report(row) for row in rows]

    def _row_to_report(self, row) -> Report:
        return Report(
            id=row[0], type=row[1], title=row[2], content=row[3],
            generated_at=datetime.fromisoformat(row[4]) if row[4] else None
        )

    def check_content_hash(self, content_hash: str) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM content_hash WHERE content_hash = ?", (content_hash,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def add_content_hash(self, content_hash: str, source: str):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO content_hash (content_hash, source) VALUES (?, ?)", (content_hash, source))
        conn.commit()
        conn.close()

    def get_trending_projects(self, days: int = 7, limit: int = 20) -> List[Project]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM projects 
            WHERE discovered_at >= datetime('now', '-' || ? || ' days')
            ORDER BY stars DESC LIMIT ?
        """, (days, limit))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_project(row) for row in rows]

    def get_recent_insights(self, days: int = 7) -> List[Insight]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM insights 
            WHERE created_at >= datetime('now', '-' || ? || ' days')
            ORDER BY created_at DESC
        """, (days,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_insight(row) for row in rows]
