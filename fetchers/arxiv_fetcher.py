import requests
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import urllib.parse
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger

logger = setup_logger("ArxivFetcher")


class ArxivFetcher:
    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"
        self.categories = [
            "cs.AI",
            "cs.LG",
            "cs.CL",
            "cs.CV",
            "stat.ML",
        ]

    def search_papers(self, query: str, max_results: int = 30) -> List[Dict[str, Any]]:
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=60)
            response.raise_for_status()
            return self._parse_arxiv_response(response.text)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching papers: {e}")
            return []

    def get_recent_papers(self, days: int = 7, max_results: int = 50) -> List[Dict[str, Any]]:
        cutoff_date = datetime.now() - timedelta(days=days)
        date_str = cutoff_date.strftime("%Y%m%d%H%M%S")

        queries = [f"cat:{cat} AND submittedDate:[{date_str} TO 99991231235959]" 
                   for cat in self.categories]

        all_papers = []
        for query in queries[:3]:
            params = {
                "search_query": query,
                "start": 0,
                "max_results": min(max_results, 30),
                "sortBy": "submittedDate",
                "sortOrder": "descending"
            }

            try:
                response = requests.get(self.base_url, params=params, timeout=60)
                response.raise_for_status()
                papers = self._parse_arxiv_response(response.text)
                all_papers.extend(papers)
            except requests.exceptions.RequestException as e:
                logger.error(f"Error getting recent papers: {e}")

        all_papers.sort(key=lambda x: x.get("published", ""), reverse=True)
        return all_papers[:max_results]

    def _parse_arxiv_response(self, xml_text: str) -> List[Dict[str, Any]]:
        papers = []
        try:
            root = ET.fromstring(xml_text)
            namespace = {"atom": "http://www.w3.org/2005/Atom"}

            for entry in root.findall("atom:entry", namespace):
                paper = {}

                title = entry.find("atom:title", namespace)
                paper["title"] = title.text.strip() if title is not None else ""

                summary = entry.find("atom:summary", namespace)
                paper["summary"] = summary.text.strip() if summary is not None else ""

                published = entry.find("atom:published", namespace)
                paper["published"] = published.text if published is not None else ""

                updated = entry.find("atom:updated", namespace)
                paper["updated"] = updated.text if updated is not None else ""

                authors = []
                for author in entry.findall("atom:author", namespace):
                    name = author.find("atom:name", namespace)
                    if name is not None:
                        authors.append(name.text)
                paper["authors"] = authors

                categories = []
                for category in entry.findall("atom:category", namespace):
                    categories.append(category.get("term", ""))
                paper["categories"] = categories

                links = {}
                for link in entry.findall("atom:link", namespace):
                    title = link.get("title", "")
                    href = link.get("href", "")
                    if title:
                        links[title] = href
                    elif href.endswith(".pdf"):
                        links["pdf"] = href
                paper["links"] = links

                paper["id"] = entry.find("atom:id", namespace).text if entry.find("atom:id", namespace) is not None else ""

                papers.append(paper)

        except ET.ParseError as e:
            logger.error(f"Error parsing arXiv response: {e}")

        return papers

    def search_ai_papers(self, limit: int = 50) -> List[Dict[str, Any]]:
        queries = [
            "large language model",
            "transformer",
            "diffusion model",
            "reinforcement learning",
            "multimodal",
            "attention mechanism",
            "neural network",
        ]

        all_papers = []
        for query in queries[:5]:
            papers = self.search_papers(query, limit=limit)
            all_papers.extend(papers)

        seen = set()
        unique_papers = []
        for paper in all_papers:
            paper_id = paper.get("id", "")
            if paper_id and paper_id not in seen:
                seen.add(paper_id)
                unique_papers.append(paper)

        return unique_papers[:limit]
