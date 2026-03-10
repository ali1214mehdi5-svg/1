from __future__ import annotations

import os
from typing import List, Dict
import requests


class NewsSearchCollector:
    """
    Uses NewsAPI (https://newsapi.org/) to find public mentions of executives in target industries/cities.
    Requires NEWSAPI_KEY in environment. If missing, returns empty list.
    Only collects public info from article metadata.
    """

    def __init__(self, queries: List[str] | None = None):
        self.api_key = os.getenv('NEWSAPI_KEY', '')
        self.queries = queries or [
            'real estate investor international',
            'founder global real estate',
            'CEO property developer Dubai',
            'family office Singapore real estate'
        ]

    def collect(self) -> List[Dict]:
        if not self.api_key:
            return []
        base = 'https://newsapi.org/v2/everything'
        out: List[Dict] = []
        for q in self.queries:
            params = {'q': q, 'language': 'en', 'sortBy': 'publishedAt', 'pageSize': 20, 'apiKey': self.api_key}
            try:
                r = requests.get(base, params=params, timeout=20)
                if r.status_code != 200:
                    continue
                data = r.json()
                for art in data.get('articles', []):
                    title = art.get('title') or ''
                    source_name = (art.get('source') or {}).get('name') or 'newsapi'
                    url = art.get('url') or ''
                    # Heuristic extraction: treat article title as prospect title; company from source or title keywords
                    record = {
                        'name': title.split('-')[0][:80],
                        'title': title[:120],
                        'company': source_name,
                        'location': '',
                        'industry': 'Real Estate' if 'real estate' in q.lower() or 'property' in q.lower() else 'Finance' if 'financ' in q.lower() else '',
                        'profile_url': url,
                        'source': 'newsapi'
                    }
                    out.append(record)
            except Exception:
                continue
        return out
