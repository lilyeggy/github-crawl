import re
from typing import List, Optional
from datetime import datetime


AI_KEYWORDS = [
    "人工智能", "AI", "LLM", "大模型", "机器学习", "深度学习",
    "神经网络", "Transformer", "GPT", "Claude", "Gemini",
    "开源", "模型", "训练", "推理", "部署",
    "LangChain", "RAG", "向量数据库", "embedding",
]


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    ai_keywords = AI_KEYWORDS
    found_keywords = []
    text_lower = text.lower()

    for keyword in ai_keywords:
        if keyword.lower() in text_lower:
            found_keywords.append(keyword)

    additional_keywords = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text)
    for kw in additional_keywords:
        if kw.lower() not in [k.lower() for k in found_keywords]:
            found_keywords.append(kw)

    return found_keywords[:max_keywords]


def extract_numbers(text: str) -> List[int]:
    numbers = re.findall(r"\b\d+\b", text)
    return [int(n) for n in numbers if len(n) <= 5]


def format_timestamp(dt: Optional[datetime] = None) -> str:
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 200) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def clean_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"&[a-zA-Z]+;", " ", text)
    return text.strip()


def extract_urls(text: str) -> List[str]:
    url_pattern = r"https?://[^\s<>\"]+"
    return re.findall(url_pattern, text)


def chinese_to_pinyin(text: str) -> str:
    pinyin_map = {
        "人工智能": "AI",
        "大语言模型": "LLM",
        "机器学习": "ML",
        "深度学习": "DL",
    }
    for cn, en in pinyin_map.items():
        text = text.replace(cn, en)
    return text


def calculate_relevance_score(text: str, keywords: List[str]) -> float:
    if not keywords:
        return 0.0

    text_lower = text.lower()
    matches = sum(1 for kw in keywords if kw.lower() in text_lower)
    return matches / len(keywords)
