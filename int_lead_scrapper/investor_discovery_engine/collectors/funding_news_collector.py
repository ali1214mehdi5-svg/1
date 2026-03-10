from __future__ import annotations

import re
from typing import List, Dict
import requests
from bs4 import BeautifulSoup


RSS_SOURCES = [
    'https://techcrunch.com/tag/funding/feed/',
    'https://www.prnewswire.com/news-releases/news-releases-list.rss',
]

KEY_PHRASES = [
    'raised funding', 'venture backed startup', 'series a', 'series b', 'company exit', 'acquired by', 'seed round'
]


class FundingNewsCollector:
    """
    Scans public funding announcement RSS feeds and press releases.
    Extracts founder_name (heuristic), company, funding_amount, industry (if found), location (if present), and source_url.
    """

    def __init__(self, rss_urls: List[str] | None = None):
        self.rss_urls = rss_urls or RSS_SOURCES

    def _parse_rss(self, url: str) -> List[Dict]:
        out: List[Dict] = []
        try:
            r = requests.get(url, timeout=20)
            if r.status_code != 200:
                return out
            soup = BeautifulSoup(r.content, 'xml')
            items = soup.find_all('item')
            for it in items[:50]:
                title = (it.title.text if it.title else '')
                desc = (it.description.text if it.description else '')
                link = (it.link.text if it.link else '')
                text = f"{title} {desc}".lower()
                if not any(k in text for k in KEY_PHRASES):
                    continue
                # Heuristic parsing
                company = ''
                founder = ''
                # Common pattern: "X raises $Y for Z" or "X raises Series A"
                m_company = re.search(r"^(.*?)\s+raises?\s+", title, re.IGNORECASE)
                if m_company:
                    company = m_company.group(1).strip()
                # Funding amount
                m_amt = re.search(r"(\$\s?\d+[\d,\.]*\s?(million|billion|m|b)?)", title, re.IGNORECASE)
                funding_amount = m_amt.group(1) if m_amt else ''
                # Founder name hints in description
                m_founder = re.search(r"founded by\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", desc)
                if m_founder:
                    founder = m_founder.group(1)
                industry = 'Real Estate' if 'real estate' in text or 'property' in text else ('Finance' if 'financ' in text else '')
                location = ''
                out.append({
                    'founder_name': founder,
                    'company': company or '',
                    'funding_amount': funding_amount,
                    'industry': industry,
                    'location': location,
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
