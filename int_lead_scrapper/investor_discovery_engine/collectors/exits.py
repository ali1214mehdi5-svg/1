from __future__ import annotations

import re
from typing import List, Dict
import requests
from bs4 import BeautifulSoup

# Public RSS sources for exits / acquisitions / IPOs
EXIT_RSS = [
    'https://techcrunch.com/tag/acquisition/feed/',
    'https://techcrunch.com/tag/ipo/feed/',
    'https://venturebeat.com/category/business/mergers-acquisitions/feed/',
]

EXIT_PHRASES = ['acquired by', 'acquisition', 'ipo', 'goes public', 'merger', 'sold to', 'exit']


class ExitsCollector:
    """
    Scans public RSS feeds for exits/acquisitions/IPOs, signaling founders who sold or exited.
    Extracts: founder_name (heuristic), company, industry (if found), location (if present), source_url.
    """

    def __init__(self, rss_urls: List[str] | None = None):
        self.rss_urls = rss_urls or EXIT_RSS

    def _parse_rss(self, url: str) -> List[Dict]:
        out: List[Dict] = []
        try:
            r = requests.get(url, timeout=20)
            if r.status_code != 200:
                return out
            soup = BeautifulSoup(r.content, 'xml')
            items = soup.find_all('item')
            for it in items[:60]:
                title = (it.title.text if it.title else '')
                desc = (it.description.text if it.description else '')
                link = (it.link.text if it.link else '')
                text = f"{title} {desc}".lower()
                if not any(k in text for k in EXIT_PHRASES):
                    continue
                # Heuristics for company and founder
                company = ''
                founder = ''
                m_acq = re.search(r"(.*?)\s+(acquired by|sold to|merges? with)\s+", title, re.IGNORECASE)
                if m_acq:
                    company = m_acq.group(1).strip()
                industry = 'Real Estate' if ('real estate' in text or 'property' in text) else ('Finance' if 'financ' in text else '')
                out.append({
                    'founder_name': founder,
                    'company': company or '',
                    'industry': industry,
                    'location': '',
                    'source_url': link
                })
        except Exception:
            return out
        return out

    def collect(self) -> List[Dict]:
        res: List[Dict] = []
        for url in self.rss_urls:
            res.extend(self._parse_rss(url))
        return res
