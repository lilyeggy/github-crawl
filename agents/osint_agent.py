from typing import Dict, Any, List
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent
from core.storage import Storage
from data.models import Project
from data.db_manager import DatabaseManager
from fetchers.github_fetcher import GitHubFetcher
from fetchers.huggingface_fetcher import HuggingFaceFetcher
from fetchers.arxiv_fetcher import ArxivFetcher
from utils.deduplication import compute_content_hash
from utils.text_processing import extract_keywords, truncate_text


class OSINTAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], db: DatabaseManager):
        super().__init__("OSINT Agent", config, db)
        self.storage = Storage()
        self.github = GitHubFetcher()
        self.huggingface = HuggingFaceFetcher()
        self.arxiv = ArxivFetcher()
        self.max_projects = config.get("max_projects_per_run", 50)

    def run(self) -> Dict[str, Any]:
        discovered = []
        sources = self.get_config_value("sources", [])

        if "github" in sources:
            discovered.extend(self._fetch_github_projects())

        if "huggingface" in sources:
            discovered.extend(self._fetch_huggingface_models())

        if "paperswithcode" in sources or "arxiv" in sources:
            discovered.extend(self._fetch_arxiv_papers())

        return {
            "projects_discovered": len(discovered),
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }

    def _fetch_github_projects(self) -> List[Dict[str, Any]]:
        self.logger.info("Fetching GitHub AI repositories")
        repos = self.github.search_ai_repos(limit=self.max_projects)
        discovered = []

        for repo in repos:
            url = repo.get("html_url", "")
            content_hash = compute_content_hash(url)

            if self.storage.is_duplicate(content_hash):
                continue

            project = Project(
                name=repo.get("name", ""),
                url=url,
                source="github",
                stars=repo.get("stargazers_count", 0),
                description=truncate_text(repo.get("description", "") or "", 200),
                topics=repo.get("topics") or [],
                language=repo.get("language") or "",
                author=repo.get("owner", {}).get("login", ""),
                discovered_at=datetime.now(),
                last_updated=datetime.now()
            )

            project_id = self.storage.save_project(project)
            self.storage.mark_as_seen(content_hash, "github")
            discovered.append({"id": project_id, "name": project.name, "stars": project.stars})
            self.logger.info(f"Discovered GitHub project: {project.name} ({project.stars} stars)")

        return discovered

    def _fetch_huggingface_models(self) -> List[Dict[str, Any]]:
        self.logger.info("Fetching HuggingFace AI models")
        models = self.huggingface.search_ai_models(limit=self.max_projects)
        discovered = []

        for model in models:
            model_id = model.get("id", "")
            url = f"https://huggingface.co/{model_id}"
            content_hash = compute_content_hash(url)

            if self.storage.is_duplicate(content_hash):
                continue

            downloads = model.get("downloads", 0)

            project = Project(
                name=model_id,
                url=url,
                source="huggingface",
                stars=downloads,
                description=truncate_text(str(model.get("cardData", {}).get("model_index", [{}])[0].get("results", [{}])[0].get("name", "")), 200),
                topics=model.get("tags") or [],
                language="",
                author=model_id.split("/")[0] if "/" in model_id else "",
                discovered_at=datetime.now(),
                last_updated=datetime.now()
            )

            project_id = self.storage.save_project(project)
            self.storage.mark_as_seen(content_hash, "huggingface")
            discovered.append({"id": project_id, "name": project.name, "downloads": downloads})
            self.logger.info(f"Discovered HuggingFace model: {model_id}")

        return discovered

    def _fetch_arxiv_papers(self) -> List[Dict[str, Any]]:
        self.logger.info("Fetching arXiv AI papers")
        papers = self.arxiv.search_ai_papers(limit=self.max_projects)
        discovered = []

        for paper in papers:
            paper_id = paper.get("id", "")
            url = paper.get("links", {}).get("pdf", paper_id)
            content_hash = compute_content_hash(paper_id)

            if self.storage.is_duplicate(content_hash):
                continue

            project = Project(
                name=(paper.get("title") or "")[:100],
                url=url,
                source="arxiv",
                stars=len(paper.get("authors") or []),
                description=truncate_text(paper.get("summary") or "", 200),
                topics=paper.get("categories") or [],
                language="",
                author=", ".join((paper.get("authors") or [])[:3]),
                discovered_at=datetime.now(),
                last_updated=datetime.now()
            )

            project_id = self.storage.save_project(project)
            self.storage.mark_as_seen(content_hash, "arxiv")
            discovered.append({"id": project_id, "title": project.name[:50]})
            self.logger.info(f"Discovered arXiv paper: {project.name[:50]}")

        return discovered
