from __future__ import annotations

from typing import Dict, List

PRIORITY_CITIES = {'Mumbai','Delhi','Dubai','Singapore','Hong Kong'}


def score_prospect(p: Dict) -> int:
    """
    Scoring rules:
    +3 title contains Founder
    +3 title contains CEO
    +3 title contains Investor
    +2 company industry contains Real Estate
    +2 industry contains Finance
    +1 location in high-net-worth cities
    +2 mentions global business (title/company contains 'global' or 'international')
    Score capped to 10.
    """
    s = 0
    title = (p.get('title') or '').lower()
    company = (p.get('company') or '').lower()
    industry = (p.get('industry') or '').lower()
    location = (p.get('location') or '')

    if 'founder' in title:
        s += 3
    if 'ceo' in title or 'chief executive' in title:
        s += 3
    if 'investor' in title:
        s += 3
    if 'real estate' in industry or 'property' in industry:
        s += 2
    if 'finance' in industry or 'investment' in industry:
        s += 2
    if any(city.lower() in (location or '').lower() for city in PRIORITY_CITIES):
        s += 1
    if 'global' in title or 'international' in title or 'global' in company or 'international' in company:
        s += 2

    return int(min(10, max(0, s)))


def infer_tags(p: Dict) -> List[str]:
    tags: List[str] = []
    title = (p.get('title') or '').lower()
    industry = (p.get('industry') or '').lower()
    if 'founder' in title:
        tags.append('founder')
    if 'developer' in title or 'developer' in industry or 'property' in industry:
        tags.append('developer')
    if 'real estate' in industry or 'property' in industry:
        tags.append('real_estate')
    if 'finance' in industry or 'invest' in industry or 'family office' in title:
        tags.append('finance')
    return tags
