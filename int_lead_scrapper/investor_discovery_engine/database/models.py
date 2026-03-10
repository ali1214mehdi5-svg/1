from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Investor:
    name: str
    title: str
    company: str
    industry: str
    location: str
    funding_signal: bool = False
    international_signal: bool = False
    score: int = 0
    source_url: str = ''
    created_at: datetime = field(default_factory=lambda: datetime.utcnow())
