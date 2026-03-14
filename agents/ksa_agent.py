from typing import Dict, Any, List
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent
from core.storage import Storage
from data.models import Insight


class KSAAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], db):
        super().__init__("Knowledge Synthesis Agent", config, db)
        self.storage = Storage()

    def run(self) -> Dict[str, Any]:
        insights_generated = []

        insights_generated.extend(self._generate_trend_insights())

        insights_generated.extend(self._generate_project_insights())

        insights_generated.extend(self._generate_industry_insights())

        return {
            "insights_generated": len(insights_generated),
            "timestamp": datetime.now().isoformat()
        }

    def _generate_trend_insights(self) -> List[Dict[str, Any]]:
        self.logger.info("Generating trend insights")

        trends = self.storage.get_trends(limit=20)
        if not trends:
            return []

        category_groups = {}
        for trend in trends:
            cat = trend.category
            if cat not in category_groups:
                category_groups[cat] = []
            category_groups[cat].append(trend)

        insights = []
        for category, cat_trends in category_groups.items():
            if len(cat_trends) >= 2:
                top_trends = sorted(cat_trends, key=lambda x: x.intensity, reverse=True)[:3]
                trend_names = [t.name for t in top_trends]

                content = f"{category}领域的主要趋势包括: {', '.join(trend_names)}。"
                content += f" 这些技术正在快速发展，预计将在未来几个月内持续增长。"

                insight = Insight(
                    title=f"AI {category} 技术趋势分析",
                    content=content,
                    category="trend",
                    confidence=0.8,
                    related_trends=[t.name for t in top_trends],
                    created_at=datetime.now()
                )
                insight_id = self.storage.save_insight(insight)
                insights.append({"id": insight_id, "category": category})
                self.logger.info(f"Generated trend insight: {insight.title}")

        return insights

    def _generate_project_insights(self) -> List[Dict[str, Any]]:
        self.logger.info("Generating project insights")

        projects = self.storage.get_trending_projects(days=7, limit=10)
        if not projects:
            return []

        high_star_projects = [p for p in projects if p.stars > 1000]
        if not high_star_projects:
            high_star_projects = projects[:5]

        project_names = [p.name for p in high_star_projects]
        total_stars = sum(p.stars for p in high_star_projects)

        content = f"本周发现 {len(projects)} 个热门AI项目。"
        content += f" 最受关注的项目包括: {', '.join(project_names[:3])}。"
        content += f" 这些项目总共获得了 {total_stars} 次关注。"

        insight = Insight(
            title="本周热门AI开源项目分析",
            content=content,
            category="project",
            confidence=0.85,
            related_projects=project_names,
            created_at=datetime.now()
        )
        insight_id = self.storage.save_insight(insight)
        self.logger.info(f"Generated project insight: {insight.title}")

        return [{"id": insight_id, "type": "project"}]

    def _generate_industry_insights(self) -> List[Dict[str, Any]]:
        self.logger.info("Generating industry insights")

        companies = self.storage.get_companies(limit=10)
        if not companies:
            return []

        active_companies = [c for c in companies if c.news]
        if not active_companies:
            return []

        company_news = {}
        for company in active_companies:
            if len(company.news) > 0:
                company_news[company.name] = len(company.news)

        sorted_companies = sorted(company_news.items(), key=lambda x: x[1], reverse=True)
        top_companies = [c[0] for c in sorted_companies[:5]]

        content = f"本周AI行业动态中，{', '.join(top_companies)} 等公司表现活跃。"
        content += f" 共追踪到 {sum(company_news.values())} 条行业新闻。"

        if any("融资" in str(c.news) or "funding" in str(c.news).lower() for c in active_companies):
            content += " 值得关注的是，多家公司获得了新的融资。"

        insight = Insight(
            title="AI行业周度动态总结",
            content=content,
            category="industry",
            confidence=0.75,
            related_companies=top_companies,
            created_at=datetime.now()
        )
        insight_id = self.storage.save_insight(insight)
        self.logger.info(f"Generated industry insight: {insight.title}")

        return [{"id": insight_id, "type": "industry"}]
