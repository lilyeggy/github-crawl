import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from utils.logger import setup_logger

logger = setup_logger("BraveSearchFetcher")


def create_session():
    session = requests.Session()
    retry = Retry(total=1, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


class BraveSearchFetcher:
    def __init__(self):
        self.api_key = settings.BRAVE_SEARCH_API_KEY
        self.base_url = "https://api.search.brave.com/res/v1/web/search"
        self.session = create_session()

    def search(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        if not self.api_key:
            logger.warning("Brave Search API key not configured")
            return []

        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key
        }

        params = {
            "q": query,
            "count": min(limit, 20)
        }

        try:
            response = self.session.get(self.base_url, headers=headers, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            return self._parse_results(data)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching with Brave: {e}")
            return []

    def _parse_results(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        results = []
        web_results = data.get("web", {}).get("results", [])

        for item in web_results:
            result = {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "description": item.get("description", ""),
                "published_date": item.get("age", ""),
                "source": item.get("source", ""),
            }
            results.append(result)

        return results

    def search_ai_news(self, limit: int = 20) -> List[Dict[str, Any]]:
        queries = [
            "AI 人工智能 大模型",
            "machine learning LLM",
            "OpenAI GPT Google Gemini",
            "AI 投资 融资",
            "开源 AI 模型",
        ]

        all_results = []
        seen = set()

        for query in queries[:3]:
            results = self.search(query, limit=limit)
            for result in results:
                url = result.get("url", "")
                if url and url not in seen:
                    seen.add(url)
                    all_results.append(result)

        return all_results[:limit]
