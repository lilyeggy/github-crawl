import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import List, Dict, Any, Optional
from pathlib import Path
import time
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from utils.logger import setup_logger

logger = setup_logger("HuggingFaceFetcher")


def create_session():
    session = requests.Session()
    retry = Retry(total=2, backoff_factor=1)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


class HuggingFaceFetcher:
    def __init__(self):
        self.token = settings.HUGGINGFACE_TOKEN
        self.base_url = "https://hf-mirror.com/api"
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"
        self.session = create_session()

    def get_trending_models(self, limit: int = 30) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/models"
        params = {
            "sort": "downloads",
            "direction": -1,
            "limit": limit,
            "full": "true"
        }

        try:
            response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting trending models: {e}")
            return []

    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}/models/{model_id}"
        try:
            response = self.session.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting model info: {e}")
            return None

    def search_models(self, query: str, limit: int = 30) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/models"
        params = {
            "search": query,
            "sort": "downloads",
            "direction": -1,
            "limit": limit,
            "full": "true"
        }

        try:
            response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching models: {e}")
            return []

    def get_trending_datasets(self, limit: int = 30) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/datasets"
        params = {
            "sort": "downloads",
            "direction": -1,
            "limit": limit,
            "full": "true"
        }

        try:
            response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting trending datasets: {e}")
            return []

    def search_ai_models(self, limit: int = 50) -> List[Dict[str, Any]]:
        queries = [
            "llm",
            "language-model",
            "text-generation",
            "chatbot",
            "code-generation",
            "embedding",
            "stable-diffusion",
            "vision",
            "multimodal",
        ]

        all_models = []
        seen = set()

        for query in queries[:5]:
            models = self.search_models(query, limit=limit)
            for model in models:
                model_id = model.get("id")
                if model_id and model_id not in seen:
                    seen.add(model_id)
                    all_models.append(model)
            time.sleep(0.3)

        all_models.sort(key=lambda x: x.get("downloads", 0), reverse=True)
        return all_models[:limit]
