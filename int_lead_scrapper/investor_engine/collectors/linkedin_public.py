from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import List, Dict

import requests
from bs4 import BeautifulSoup  # lightweight parser; no scraping of private data


@dataclass
class ProspectRecord:
    name: str
    title: str
    company: str
    location: str
    industry: str
    profile_url: str
    source: str


class LinkedInPublicCollector:
    """
    Collects PUBLIC information from provided LinkedIn public profile URLs.
    Does not scrape emails/phones; only uses meta tags and visible headers.

    Configure via:
      - LINKEDIN_PROFILE_URLS: comma-separated list of public profile URLs
    """

    def __init__(self, urls: List[str] | None = None):
        if urls is None:
            env_urls = os.getenv('LINKEDIN_PROFILE_URLS', '')
            urls = [u.strip() for u in env_urls.split(',') if u.strip()]
        self.urls = urls

    def collect(self) -> List[Dict]:
        out: List[Dict] = []
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; InvestorEngineBot/1.0; +https://example.com/bot)'
        }
        for url in self.urls:
            try:
                resp = requests.get(url, headers=headers, timeout=15)
                if resp.status_code != 200:
                    continue
                soup = BeautifulSoup(resp.text, 'html.parser')
                # Try OpenGraph meta tags
                og_title = soup.find('meta', property='og:title')
                og_desc = soup.find('meta', property='og:description')
                title_text = og_title['content'] if og_title and og_title.get('content') else ''
                desc_text = og_desc['content'] if og_desc and og_desc.get('content') else ''
                # Heuristic parsing
                name = title_text.split('|')[0].strip() if title_text else ''
                headline = desc_text
                company = ''
                # sometimes headline like 'Founder at XYZ | Location'
                m = re.search(r'at\s+([^|·]+)', headline, re.IGNORECASE)
                if m:
                    company = m.group(1).strip()
                # No private contact collection; only high-level info
                record = {
                    'name': name or '',
                    'title': headline or '',
                    'company': company or '',
                    'location': '',
                    'industry': '',
                    'profile_url': url,
                    'source': 'linkedin_public'
                }
                out.append(record)
            except Exception:
                continue
        return out
