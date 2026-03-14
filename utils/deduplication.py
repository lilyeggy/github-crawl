import hashlib
import re
from typing import Optional


def compute_content_hash(content: str) -> str:
    normalized = normalize_text(content)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s\u4e00-\u9fff]", "", text)
    return text


def is_similar(text1: str, text2: str, threshold: float = 0.8) -> bool:
    norm1 = normalize_text(text1)
    norm2 = normalize_text(text2)

    if norm1 == norm2:
        return True

    if len(norm1) == 0 or len(norm2) == 0:
        return False

    longer = max(len(norm1), len(norm2))
    shorter = min(len(norm1), len(norm2))

    if longer == 0:
        return True

    return (longer - levenshtein_distance(norm1, norm2)) / longer >= threshold


def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def extract_key_info(title: str, content: str) -> dict:
    keywords = re.findall(r"[\w\u4e00-\u9fff]{2,}", f"{title} {content}")
    return {
        "keywords": list(set(keywords)),
        "length": len(content),
    }
