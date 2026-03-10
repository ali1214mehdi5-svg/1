from __future__ import annotations

import os
from typing import List, Dict
import requests


class CompanyDirectoryCollector:
    """
    Collect from public company directories (e.g., OpenCorporates) using their official APIs.
    Requires OPEN_CORPORATES_API_KEY (optional; results limited without key).
    This collector searches for companies relevant to real estate/finance in target cities/countries.
    Captures high-level professional records for prospect inference (company + keywords) without personal contacts.
    """

    def __init__(self, queries: List[str] | None = None, jurisdictions: List[str] | None = None):
        self.api_key = os.getenv('OPEN_CORPORATES_API_KEY', '')
        self.queries = queries or ['real estate', 'property', 'developer', 'finance']
        self.jurisdictions = jurisdictions or ['ae', 'in', 'sg', 'hk', 'ca']  # UAE, India, Singapore, Hong Kong, Canada

    def collect(self) -> List[Dict]:
        base = 'https://api.opencorporates.com/v0.4/companies/search'
        out: List[Dict] = []
        for q in self.queries:
            for j in self.jurisdictions:
                params = {'q': q, 'jurisdiction_code': j}
                if self.api_key:
                    params['api_token'] = self.api_key
                try:
                    r = requests.get(base, params=params, timeout=20)
                    if r.status_code != 200:
                        continue
                    data = r.json()
                    companies = data.get('results', {}).get('companies', [])
                    for comp in companies[:20]:  # limit per query
                        c = comp.get('company', {})
                        name = c.get('name') or ''
                        industry = 'Real Estate' if 'real' in q.lower() or 'property' in q.lower() else 'Finance' if 'financ' in q.lower() else ''
                        record = {
                            'name': name,  # a company; for prospect, we'll use company as proxy
                            'title': 'Company Record',
                            'company': name,
                            'location': c.get('registered_address_in_full') or (c.get('jurisdiction_code') or '').upper(),
                            'industry': industry,
                            'profile_url': f"https://opencorporates.com/companies/{c.get('jurisdiction_code')}/{c.get('company_number')}",
                            'source': 'opencorporates'
                        }
                        out.append(record)
                except Exception:
                    continue
        return out
