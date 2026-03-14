import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from data.models import Report
from utils.logger import setup_logger

logger = setup_logger("ReportGenerator")


class ReportGenerator:
    def __init__(self):
        self.output_dir = settings.REPORT_CONFIG["output_dir"]
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_daily_brief(self, storage) -> Report:
        logger.info("Generating daily AI brief")

        projects = storage.get_trending_projects(days=1, limit=10)
        insights = storage.get_recent_insights(days=1)
        trends = storage.get_trends(limit=10)
        companies = storage.get_companies(limit=5)

        content_parts = []

        content_parts.append("# AI 每日简报")
        content_parts.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        content_parts.append("## 今日热门开源项目")
        if projects:
            for i, p in enumerate(projects[:5], 1):
                content_parts.append(f"{i}. **{p.name}** ({p.stars} stars)")
                if p.description:
                    content_parts.append(f"   - {p.description[:100]}")
        else:
            content_parts.append("暂无新项目")

        content_parts.append("\n## 今日技术趋势")
        if trends:
            for trend in trends[:5]:
                content_parts.append(f"- **{trend.name}** ({trend.category}) - 强度: {trend.intensity:.2f}")
        else:
            content_parts.append("暂无新趋势")

        content_parts.append("\n## 行业动态")
        if companies:
            for company in companies[:3]:
                content_parts.append(f"- **{company.name}**: {len(company.news)} 条新闻")
        else:
            content_parts.append("暂无行业动态")

        content_parts.append("\n## 智能洞察")
        if insights:
            for insight in insights[:3]:
                content_parts.append(f"- **{insight.title}**")
                content_parts.append(f"  {insight.content[:100]}...")
        else:
            content_parts.append("暂无新洞察")

        content = "\n".join(content_parts)

        report = Report(
            type="daily_brief",
            title=f"AI Daily Brief - {datetime.now().strftime('%Y-%m-%d')}",
            content=content,
            generated_at=datetime.now()
        )

        self._save_report(report, "daily_brief")

        return report

    def generate_weekly_report(self, storage) -> Report:
        logger.info("Generating weekly AI trend report")

        projects = storage.get_trending_projects(days=7, limit=20)
        insights = storage.get_recent_insights(days=7)
        trends = storage.get_trends(limit=20)
        companies = storage.get_companies(limit=10)

        content_parts = []

        content_parts.append("# AI 周度趋势报告")
        content_parts.append(f"\n报告周期: 最近7天")
        content_parts.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        content_parts.append("## 本周热门开源项目")
        if projects:
            for i, p in enumerate(projects[:10], 1):
                content_parts.append(f"{i}. **{p.name}** ({p.stars} stars) - {p.source}")
                if p.description:
                    content_parts.append(f"   - {p.description[:100]}")
        else:
            content_parts.append("暂无新项目")

        content_parts.append("\n## 技术趋势分析")
        if trends:
            category_groups = {}
            for trend in trends:
                cat = trend.category
                if cat not in category_groups:
                    category_groups[cat] = []
                category_groups[cat].append(trend)

            for category, cat_trends in category_groups.items():
                content_parts.append(f"\n### {category}")
                for trend in sorted(cat_trends, key=lambda x: x.intensity, reverse=True)[:5]:
                    content_parts.append(f"- **{trend.name}** (强度: {trend.intensity:.2f})")
        else:
            content_parts.append("暂无趋势数据")

        content_parts.append("\n## 行业重点公司")
        if companies:
            for company in companies[:5]:
                content_parts.append(f"\n### {company.name}")
                content_parts.append(f"新闻数量: {len(company.news)}")
                if company.products:
                    content_parts.append(f"产品发布: {len(company.products)}")
                if company.funding:
                    content_parts.append(f"融资动态: {len(company.funding)}")
        else:
            content_parts.append("暂无公司数据")

        content_parts.append("\n## 本周智能洞察总结")
        if insights:
            for insight in insights[:5]:
                content_parts.append(f"\n### {insight.title}")
                content_parts.append(f"置信度: {insight.confidence:.0%}")
                content_parts.append(f"{insight.content}")
        else:
            content_parts.append("暂无洞察")

        content = "\n".join(content_parts)

        report = Report(
            type="weekly_report",
            title=f"AI Weekly Trend Report - {datetime.now().strftime('%Y-W%W')}",
            content=content,
            generated_at=datetime.now()
        )

        self._save_report(report, "weekly_report")

        return report

    def generate_landscape_analysis(self, storage) -> Report:
        logger.info("Generating AI industry landscape analysis")

        projects = storage.get_projects(limit=100)
        trends = storage.get_trends(limit=50)
        companies = storage.get_companies(limit=20)
        insights = storage.get_insights(limit=50)

        content_parts = []

        content_parts.append("# AI 产业全景分析")
        content_parts.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        content_parts.append("## 开源生态概览")
        sources = {}
        for p in projects:
            src = p.source
            if src not in sources:
                sources[src] = 0
            sources[src] += 1

        for src, count in sources.items():
            content_parts.append(f"- **{src}**: {count} 个项目")

        if projects:
            top_projects = sorted(projects, key=lambda x: x.stars, reverse=True)[:10]
            content_parts.append("\n### Top 10 项目")
            for i, p in enumerate(top_projects, 1):
                content_parts.append(f"{i}. **{p.name}** ({p.stars} stars)")

        content_parts.append("\n## 技术趋势全景")
        if trends:
            category_groups = {}
            for trend in trends:
                cat = trend.category
                if cat not in category_groups:
                    category_groups[cat] = []
                category_groups[cat].append(trend)

            for category, cat_trends in category_groups.items():
                content_parts.append(f"\n### {category}")
                top = sorted(cat_trends, key=lambda x: x.intensity, reverse=True)[:3]
                for t in top:
                    content_parts.append(f"- {t.name} (强度: {t.intensity:.2f})")

        content_parts.append("\n## 主要公司布局")
        if companies:
            for company in companies[:10]:
                content_parts.append(f"\n### {company.name}")
                content_parts.append(f"- 新闻: {len(company.news)}")
                content_parts.append(f"- 产品: {len(company.products)}")
                content_parts.append(f"- 融资: {len(company.funding)}")

        content_parts.append("\n## 关键洞察")
        if insights:
            high_confidence = [i for i in insights if i.confidence >= 0.7]
            for insight in high_confidence[:5]:
                content_parts.append(f"\n### {insight.title}")
                content_parts.append(f"置信度: {insight.confidence:.0%}")
                content_parts.append(f"{insight.content}")

        content = "\n".join(content_parts)

        report = Report(
            type="landscape",
            title=f"AI Industry Landscape - {datetime.now().strftime('%Y-%m')}",
            content=content,
            generated_at=datetime.now()
        )

        self._save_report(report, "landscape")

        return report

    def _save_report(self, report: Report, prefix: str):
        date_str = datetime.now().strftime("%Y%m%d")

        md_file = self.output_dir / f"{prefix}_{date_str}.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(report.content)
        logger.info(f"Saved report to {md_file}")

        json_file = self.output_dir / f"{prefix}_{date_str}.json"
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
        logger.info(f"Saved report to {json_file}")
