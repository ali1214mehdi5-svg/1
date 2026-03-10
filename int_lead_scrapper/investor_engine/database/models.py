from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Prospect:
    name: str
    title: str
    company: str
    location: str
    industry: str
    profile_url: str
    source: str
    score: int = 0
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.utcnow())
