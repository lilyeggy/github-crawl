from typing import Dict, Any, List
from datetime import datetime
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent
from core.storage import Storage
from data.models import Trend
from fetchers.github_fetcher import GitHubFetcher
from fetchers.arxiv_fetcher import ArxivFetcher
from fetchers.chinese_platforms import ChinesePlatformsFetcher


class TTAAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], db):
        super().__init__("Technology Trend Analysis Agent", config, db)
        self.storage = Storage()
        self.github = GitHubFetcher()
        self.arxiv = ArxivFetcher()
        self.chinese = ChinesePlatformsFetcher()
        self.trend_window = config.get("trend_window_days", 30)

        self.trend_categories = {
            "LLM": ["llm", "large language model", "gpt", "gemma", "claude", "gemini", "大模型", "语言模型"],
            "Multimodal": ["multimodal", "vision", "image generation", "video generation", "多模态", "文生图", "文生视频"],
            "RAG": ["rag", "retrieval", "vector database", "embedding", "检索增强"],
            "Agent": ["agent", "autonomous", "tool use", "代理", "智能体"],
            "Efficiency": ["quantization", "distillation", "pruning", "efficient", "加速", "优化"],
            "Training": ["fine-tuning", "rlhf", "dpo", "continual learning", "微调", "强化学习"],
        }

    def run(self) -> Dict[str, Any]:
        trends = []
        sources = self.get_config_value("sources", [])

        if "github" in sources:
            trends.extend(self._analyze_github_trends())

        if "arxiv" in sources:
            trends.extend(self._analyze_arxiv_trends())

        if "v2ex" in sources or "juejin" in sources:
            trends.extend(self._analyze_chinese_tech_trends())

        return {
            "trends_identified": len(trends),
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }

    def _analyze_github_trends(self) -> List[Dict[str, Any]]:
        self.logger.info("Analyzing GitHub technology trends")

        topics = [
            "machine-learning", "deep-learning", "neural-network",
            "transformer", "llm", "langchain", "rag",
            "stable-diffusion", "pytorch", "tensorflow",
            "gpt", "chatgpt", "embedding", "vector-database",
            "agent", "autonomous", "fine-tuning", "rlhf"
        ]

        all_topics = []
        for topic in topics:
            repos = self.github.search_repositories(topic, limit=20)
            for repo in repos:
                all_topics.extend(repo.get("topics", []))
            import time
            time.sleep(0.5)

        topic_counts = Counter(all_topics)
        trend_signals = []

        for topic, count in topic_counts.most_common(20):
            category = self._categorize_topic(topic)
            if category:
                trend = Trend(
                    name=topic,
                    category=category,
                    signals={
                        "github_count": count,
                        "sources": ["github"]
                    },
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    intensity=min(count / 100, 1.0)
                )
                self.storage.save_trend(trend)
                trend_signals.append({"topic": topic, "category": category, "count": count})

        return trend_signals

    def _analyze_arxiv_trends(self) -> List[Dict[str, Any]]:
        self.logger.info("Analyzing arXiv paper trends")

        papers = self.arxiv.get_recent_papers(days=30, max_results=100)

        all_categories = []
        for paper in papers:
            all_categories.extend(paper.get("categories", []))

        category_counts = Counter(all_categories)
        trend_signals = []

        for category, count in category_counts.most_common(15):
            if any(cat in category for cat in ["cs.AI", "cs.LG", "cs.CL", "cs.CV", "stat.ML"]):
                trend = Trend(
                    name=category,
                    category="research",
                    signals={
                        "arxiv_count": count,
                        "sources": ["arxiv"]
                    },
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    intensity=min(count / 50, 1.0)
                )
                self.storage.save_trend(trend)
                trend_signals.append({"category": category, "count": count})

        return trend_signals

    def _analyze_chinese_tech_trends(self) -> List[Dict[str, Any]]:
        self.logger.info("Analyzing Chinese tech discussions")

        queries = [
            "AI 大模型 技术",
            "机器学习 深度学习",
            "Transformer GPT",
            "开源 模型",
        ]

        all_keywords = []
        for query in queries:
            results = self.chinese.search_all_chinese(query, limit=20)
            for result in results:
                title = result.get("title", "")
                desc = result.get("description", "")
                all_keywords.extend(self._extract_keywords(f"{title} {desc}"))

        keyword_counts = Counter(all_keywords)
        trend_signals = []

        for keyword, count in keyword_counts.most_common(20):
            category = self._categorize_topic(keyword)
            if category:
                trend = Trend(
                    name=keyword,
                    category=category,
                    signals={
                        "chinese_count": count,
                        "sources": ["v2ex", "juejin"]
                    },
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    intensity=min(count / 20, 1.0)
                )
                self.storage.save_trend(trend)
                trend_signals.append({"keyword": keyword, "category": category, "count": count})

        return trend_signals

    def _categorize_topic(self, topic: str) -> str:
        topic_lower = topic.lower()
        for category, keywords in self.trend_categories.items():
            for keyword in keywords:
                if keyword in topic_lower or topic_lower in keyword:
                    return category
        return "other"

    def _extract_keywords(self, text: str) -> List[str]:
        keywords = []
        for category, cats in self.trend_categories.items():
            for keyword in cats:
                if keyword.lower() in text.lower():
                    keywords.append(keyword)
        return keywords
