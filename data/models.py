from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import json


@dataclass
class Project:
    id: Optional[int] = None
    name: str = ""
    url: str = ""
    source: str = ""
    stars: int = 0
    description: str = ""
    topics: list = field(default_factory=list)
    language: str = ""
    author: str = ""
    discovered_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "source": self.source,
            "stars": self.stars,
            "description": self.description,
            "topics": self.topics,
            "language": self.language,
            "author": self.author,
            "discovered_at": self.discovered_at.isoformat() if self.discovered_at else None,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }

    @classmethod
    def from_dict(cls, data):
        data = data.copy()
        for field_name in ["discovered_at", "last_updated"]:
            if data.get(field_name) and isinstance(data[field_name], str):
                data[field_name] = datetime.fromisoformat(data[field_name])
        if data.get("topics") and isinstance(data["topics"], str):
            data["topics"] = json.loads(data["topics"])
        return cls(**data)


@dataclass
class Trend:
    id: Optional[int] = None
    name: str = ""
    category: str = ""
    signals: dict = field(default_factory=dict)
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    intensity: float = 0.0

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "signals": self.signals,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "intensity": self.intensity,
        }


@dataclass
class Company:
    id: Optional[int] = None
    name: str = ""
    source: str = ""
    news: list = field(default_factory=list)
    products: list = field(default_factory=list)
    funding: list = field(default_factory=list)
    last_updated: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "source": self.source,
            "news": self.news,
            "products": self.products,
            "funding": self.funding,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }


@dataclass
class Insight:
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    category: str = ""
    confidence: float = 0.0
    related_projects: list = field(default_factory=list)
    related_trends: list = field(default_factory=list)
    related_companies: list = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "category": self.category,
            "confidence": self.confidence,
            "related_projects": self.related_projects,
            "related_trends": self.related_trends,
            "related_companies": self.related_companies,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


@dataclass
class Report:
    id: Optional[int] = None
    type: str = ""
    title: str = ""
    content: str = ""
    generated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "content": self.content,
            "generated_at": self.generated_at.isoformat() if self.generated_at else None,
        }


@dataclass
class Signal:
    source: str = ""
    type: str = ""
    value: any = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

    def to_dict(self):
        return {
            "source": self.source,
            "type": self.type,
            "value": self.value,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "metadata": self.metadata,
        }
