from __future__ import annotations

import os
from typing import List, Dict
import requests


class CorporateRegistryCollector:
    """
    Pulls public company and officer data from OpenCorporates (or similar) official API.
    No scraping of private data. Requires optional OPEN_CORPORATES_API_KEY.

    Extracted fields per record:
      - name: officer or company principal (if available)
      - title: director/founder/owner (heuristic from officer role)
      - company_name
      - company_industry (heuristic based on query)
      - company_location (registered address or jurisdiction)
      - company_revenue (None; registries rarely provide; kept for compatibility)
      - source_url
    """

    def __init__(self, queries: List[str] | None = None, jurisdictions: List[str] | None = None):
        self.api_key = os.getenv('OPEN_CORPORATES_API_KEY', '')
        self.queries = queries or ['real estate', 'property', 'developer', 'finance', 'investment']
        self.jurisdictions = jurisdictions or ['ae', 'in', 'sg', 'hk', 'ca']

    def _search_companies(self, q: str, j: str) -> List[Dict]:
        base = 'https://api.opencorporates.com/v0.4/companies/search'
        params = {'q': q, 'jurisdiction_code': j}
        if self.api_key:
            params['api_token'] = self.api_key
        try:
            r = requests.get(base, params=params, timeout=20)
            if r.status_code != 200:
                return []
            data = r.json()
            companies = data.get('results', {}).get('companies', [])
            out: List[Dict] = []
            for comp in companies[:20]:
                c = comp.get('company', {})
                name = c.get('name') or ''
                ind = 'Real Estate' if 'real' in q.lower() or 'property' in q.lower() else ('Finance' if 'financ' in q.lower() or 'invest' in q.lower() else '')
                out.append({
                    'name': name,
                    'title': 'Company',
                    'company_name': name,
                    'company_industry': ind,
                    'company_location': c.get('registered_address_in_full') or (c.get('jurisdiction_code') or '').upper(),
                    'company_revenue': None,
                    'source_url': f"https://opencorporates.com/companies/{c.get('jurisdiction_code')}/{c.get('company_number')}"
                })
            return out
        except Exception:
            return []

    def _search_officers(self, q: str, j: str) -> List[Dict]:
        base = 'https://api.opencorporates.com/v0.4/officers/search'
        params = {'q': q, 'jurisdiction_code': j}
        if self.api_key:
            params['api_token'] = self.api_key
        try:
            r = requests.get(base, params=params, timeout=20)
            if r.status_code != 200:
                return []
            data = r.json()
            officers = data.get('results', {}).get('officers', [])
            out: List[Dict] = []
            for off in officers[:30]:
                o = off.get('officer', {})
                role = (o.get('position') or '').lower()
                title = 'director' if 'director' in role else ('owner' if 'owner' in role else ('founder' if 'founder' in role else 'officer'))
                company_name = (o.get('company') or {}).get('name') or ''
                out.append({
                    'name': o.get('name') or '',
                    'title': title,
                    'company_name': company_name,
                    'company_industry': '',
                    'company_location': (o.get('company') or {}).get('jurisdiction_code') or '',
                    'company_revenue': None,
                    'source_url': f"https://opencorporates.com/officers/{o.get('officer_id')}"
                })
            return out
        except Exception:
            return []

    def collect(self) -> List[Dict]:
        out: List[Dict] = []
        for q in self.queries:
            for j in self.jurisdictions:
                out.extend(self._search_companies(q, j))
                out.extend(self._search_officers(q, j))
        return out
