from typing import Dict, Any, List
from datetime import datetime
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent
from core.storage import Storage
from data.models import Company
from fetchers.chinese_platforms import ChinesePlatformsFetcher
from fetchers.brave_search import BraveSearchFetcher
from utils.deduplication import compute_content_hash
from utils.text_processing import extract_keywords, truncate_text


class AIIAAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], db):
        super().__init__("AI Industry Intelligence Agent", config, db)
        self.storage = Storage()
        self.chinese = ChinesePlatformsFetcher()
        self.brave_search = BraveSearchFetcher()

        self.ai_companies = {
            "OpenAI": ["OpenAI", "ChatGPT", "GPT-4", "Sora"],
            "Google": ["Google", "Gemini", "DeepMind", "PaLM"],
            "Meta": ["Meta", "Llama", "Facebook AI"],
            "Microsoft": ["Microsoft", "Copilot", "Azure AI"],
            "Anthropic": ["Anthropic", "Claude"],
            "百度": ["百度", "文心一言", "ERNIE"],
            "阿里巴巴": ["阿里", "通义千问", "Qwen"],
            "腾讯": ["腾讯", "混元", "AI Lab"],
            "字节跳动": ["字节跳动", "豆包"],
            "华为": ["华为", "盘古", "昇腾"],
        }

    def run(self) -> Dict[str, Any]:
        news_items = []
        sources = self.get_config_value("sources", [])

        news_items.extend(self._fetch_chinese_news())

        companies = self._extract_company_news(news_items)

        return {
            "news_items": len(news_items),
            "companies_tracked": len(companies),
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }

    def _fetch_chinese_news(self) -> List[Dict[str, Any]]:
        self.logger.info("Fetching Chinese AI industry news")

        queries = [
            "AI 人工智能 大模型 发布",
            "AI 公司 融资 投资",
            "ChatGPT GPT 大模型",
            "开源 AI 模型 发布",
            "AI 产品 发布",
            "中国 AI 发展",
        ]

        all_news = []
        seen = set()

        for query in queries:
            results = self.chinese.search_all_chinese(query, limit=30)
            for result in results:
                url = result.get("url", "")
                content_hash = compute_content_hash(url)

                if url in seen or self.storage.is_duplicate(content_hash):
                    continue

                seen.add(url)
                self.storage.mark_as_seen(content_hash, "industry_news")

                news_item = {
                    "title": result.get("title", ""),
                    "url": url,
                    "description": result.get("description", ""),
                    "source": result.get("source", ""),
                    "published_date": result.get("published_date", ""),
                    "timestamp": datetime.now().isoformat(),
                    "keywords": extract_keywords(result.get("title", "") + " " + result.get("description", ""))
                }
                all_news.append(news_item)
                self.logger.info(f"Found news: {news_item['title'][:50]}")

        return all_news

    def _extract_company_news(self, news_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.logger.info("Extracting company information from news")

        company_data = {}

        for company, aliases in self.ai_companies.items():
            for news in news_items:
                text = f"{news.get('title', '')} {news.get('description', '')}"
                if any(alias.lower() in text.lower() for alias in aliases):
                    if company not in company_data:
                        company_data[company] = {
                            "name": company,
                            "news": [],
                            "products": [],
                            "funding": []
                        }

                    company_data[company]["news"].append({
                        "title": news.get("title", ""),
                        "url": news.get("url", ""),
                        "source": news.get("source", ""),
                        "timestamp": news.get("timestamp", "")
                    })

                    if any(keyword in text.lower() for keyword in ["发布", "产品", "上线", "release", "launch"]):
                        company_data[company]["products"].append({
                            "title": news.get("title", ""),
                            "url": news.get("url", ""),
                            "timestamp": news.get("timestamp", "")
                        })

                    if any(keyword in text.lower() for keyword in ["融资", "投资", "funding", "investment", "估值"]):
                        company_data[company]["funding"].append({
                            "title": news.get("title", ""),
                            "url": news.get("url", ""),
                            "timestamp": news.get("timestamp", "")
                        })

        saved_companies = []
        for company_name, data in company_data.items():
            if data["news"]:
                company = Company(
                    name=company_name,
                    source="industry_news",
                    news=data["news"][:10],
                    products=data["products"][:5],
                    funding=data["funding"][:5],
                    last_updated=datetime.now()
                )
                company_id = self.storage.save_company(company)
                saved_companies.append({"id": company_id, "name": company_name, "news_count": len(data["news"])})
                self.logger.info(f"Tracked company: {company_name} ({len(data['news'])} news)")

        return saved_companies
