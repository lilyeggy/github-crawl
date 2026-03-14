import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from utils.logger import setup_logger

logger = setup_logger("ChinesePlatformsFetcher")


class ChinesePlatformsFetcher:
    def __init__(self):
        self.brave_search = None
        try:
            from .brave_search import BraveSearchFetcher
            self.brave_search = BraveSearchFetcher()
        except Exception as e:
            logger.warning(f"Could not initialize Brave Search: {e}")

    def search_zhihu(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:zhihu.com", limit)
            for r in results:
                r["source"] = "知乎"
            return results

        fallback_queries = [
            "AI 大模型 知乎",
            "人工智能 知乎 讨论",
        ]

        all_results = []
        for q in fallback_queries[:3]:
            if self.brave_search:
                results = self.brave_search.search(q, limit)
                all_results.extend(results)

        return [{"title": r.get("title", ""), "url": r.get("url", ""),
                 "description": r.get("description", ""), "source": "知乎"}
                for r in all_results[:limit]]

    def search_v2ex(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:v2ex.com", limit)
            for r in results:
                r["source"] = "V2EX"
            return results
        return []

    def search_juejin(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:juejin.cn", limit)
            for r in results:
                r["source"] = "掘金"
            return results
        return []

    def search_36kr(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:36kr.com", limit)
            for r in results:
                r["source"] = "36Kr"
            return results
        return []

    def search_huxiu(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:huxiu.com", limit)
            for r in results:
                r["source"] = "虎嗅"
            return results
        return []

    def search_ithome(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:ithome.com", limit)
            for r in results:
                r["source"] = "IT之家"
            return results
        return []

    def search_csdn(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:csdn.net", limit)
            for r in results:
                r["source"] = "CSDN"
            return results
        return []

    def search_bilibili(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        if self.brave_search:
            results = self.brave_search.search(f"{query} site:bilibili.com", limit)
            for r in results:
                r["source"] = "Bilibili"
            return results
        return []

    def search_all_chinese(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        all_results = []

        all_results.extend(self.search_zhihu(query, limit))
        all_results.extend(self.search_v2ex(query, limit))
        all_results.extend(self.search_juejin(query, limit))
        all_results.extend(self.search_36kr(query, limit))
        all_results.extend(self.search_huxiu(query, limit))
        all_results.extend(self.search_ithome(query, limit))
        all_results.extend(self.search_csdn(query, limit))
        all_results.extend(self.search_bilibili(query, limit))

        seen = set()
        unique_results = []
        for r in all_results:
            url = r.get("url", "")
            if url and url not in seen:
                seen.add(url)
                unique_results.append(r)

        return unique_results[:limit]

    def get_ai_industry_news(self, limit: int = 50) -> List[Dict[str, Any]]:
        queries = [
            "AI 人工智能 融资",
            "大模型 发布",
            "AI 公司 产品",
            "ChatGPT Claude Gemini",
            "开源 AI 模型",
            "AI 投资 动态",
            "中国 AI 发展",
            "机器学习 深度学习",
        ]

        all_results = []
        for query in queries:
            results = self.search_all_chinese(query, limit)
            all_results.extend(results)

        seen = set()
        unique_results = []
        for r in all_results:
            url = r.get("url", "")
            if url and url not in seen:
                seen.add(url)
                unique_results.append(r)

        return unique_results[:limit]
