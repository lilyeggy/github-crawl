import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import time
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from utils.logger import setup_logger
from utils.deduplication import compute_content_hash

logger = setup_logger("GitHubFetcher")


def create_session():
    session = requests.Session()
    retry = Retry(total=2, backoff_factor=1)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


class GitHubFetcher:
    def __init__(self):
        self.token = settings.GITHUB_TOKEN
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
        self.session = create_session()

    def search_repositories(self, query: str, language: Optional[str] = None, 
                           limit: int = 30) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/search/repositories"
        params = {
            "q": f"{query} in:name,description,readme",
            "sort": "stars",
            "order": "desc",
            "per_page": min(limit, 100)
        }
        if language:
            params["q"] += f" language:{language}"

        try:
            response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("items", [])
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching repositories: {e}")
            return []

    def get_trending_repos(self, language: Optional[str] = None, 
                          limit: int = 30) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/search/repositories"
        date_since = datetime.now().replace(hour=0, minute=0, second=0)
        date_str = date_since.strftime("%Y-%m-%dT%H:%M:%SZ")

        params = {
            "q": f"created:>{date_str}",
            "sort": "stars",
            "order": "desc",
            "per_page": min(limit, 100)
        }

        if language:
            params["q"] += f" language:{language}"

        try:
            response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("items", [])
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting trending repos: {e}")
            return []

    def get_repo_details(self, owner: str, repo: str) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/repos/{owner}/{repo}"
        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting repo details: {e}")
            return None

    def get_repo_topics(self, owner: str, repo: str) -> List[str]:
        url = f"{self.base_url}/repos/{owner}/{repo}/topics"
        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("names", [])
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting repo topics: {e}")
            return []

    def search_ai_repos(self, limit: int = 50) -> List[Dict[str, Any]]:
        queries = [
            "machine-learning",
            "deep-learning",
            "neural-network",
            "transformer",
            "llm",
            "gpt",
            "langchain",
            "rag",
            "embedding",
            "pytorch",
            "tensorflow",
        ]

        all_repos = []
        seen = set()

        for query in queries[:5]:
            repos = self.search_repositories(query, limit=limit)
            for repo in repos:
                repo_id = repo.get("id")
                if repo_id and repo_id not in seen:
                    seen.add(repo_id)
                    all_repos.append(repo)
            time.sleep(0.5)

        all_repos.sort(key=lambda x: x.get("stargazers_count", 0), reverse=True)
        return all_repos[:limit]
