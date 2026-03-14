import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
DB_PATH = DATA_DIR / "ai_monitor.db"

BRAVE_SEARCH_API_KEY = os.environ.get("BRAVE_SEARCH_API_KEY", "")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
HUGGINGFACE_TOKEN = os.environ.get("HUGGINGFACE_TOKEN", "")

AGENT_CONFIGS = {
    "osint": {
        "enabled": True,
        "interval_hours": 24,
        "sources": ["github", "huggingface", "paperswithcode", "arxiv"],
        "max_projects_per_run": 50,
    },
    "ttaa": {
        "enabled": True,
        "interval_hours": 24,
        "sources": ["github", "arxiv", "v2ex", "juejin"],
        "trend_window_days": 30,
    },
    "aiia": {
        "enabled": True,
        "interval_hours": 24,
        "sources": ["36kr", "huxiu", "ithome", "zhihu", "bilibili"],
    },
    "ksa": {
        "enabled": True,
        "daily_brief": True,
        "weekly_report": True,
    },
}

SCHEDULER_CONFIG = {
    "daily_hour": 0,
    "daily_minute": 0,
    "weekly_day": 6,
    "hourly_interval_minutes": 60,
}

REPORT_CONFIG = {
    "output_dir": OUTPUT_DIR / "reports",
    "formats": ["json", "markdown"],
}

LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": DATA_DIR / "logs" / "ai_monitor.log",
}

AI_KEYWORDS = [
    "人工智能", "AI", "LLM", "大模型", "机器学习", "深度学习",
    "神经网络", "Transformer", "GPT", "Claude", "Gemini",
    "开源", "模型", "训练", "推理", "部署",
    "LangChain", "RAG", "向量数据库", "embedding",
]

CHINESE_SOURCES = {
    "zhihu": "https://www.zhihu.com/search",
    "v2ex": "https://www.v2ex.com",
    "juejin": "https://juejin.cn",
    "csdn": "https://blog.csdn.net",
    "36kr": "https://www.36kr.com",
    "huxiu": "https://www.huxiu.com",
    "ithome": "https://www.ithome.com",
    "bilibili": "https://www.bilibili.com",
}

GLOBAL_SOURCES = {
    "github": "https://api.github.com",
    "huggingface": "https://huggingface.co/api",
    "paperswithcode": "https://paperswithcode.com/api/v1",
    "arxiv": "http://export.arxiv.org/api/query",
}
