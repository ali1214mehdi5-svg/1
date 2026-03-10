from __future__ import annotations

from typing import Dict

PRIORITY_CITIES = {'mumbai','delhi','bangalore','dubai','singapore','hong kong'}
PRIORITY_COUNTRIES = {'india','china','uae','singapore'}


def detect_signals(rec: Dict) -> Dict[str, bool]:
    title = (rec.get('title') or '').lower()
    industry = (rec.get('industry') or '').lower()
    location = (rec.get('location') or '').lower()
    company = (rec.get('company') or rec.get('company_name') or '').lower()
    text = ' '.join([title, industry, location, company, rec.get('source_url','')]).lower()

    # Founder role
    founder_role = any(k in title for k in ['founder','co-founder','owner','principal'])

    # Funding signals
    raised_funding = any(k in text for k in ['raised','series a','series b','series c','seed round','pre-seed','venture backed','ipo'])

    # Exit events
    exit_event = any(k in text for k in ['acquired by','acquisition','ipo','goes public','merger','sold to','exit'])

    # Industry signals
    real_estate = any(k in industry for k in ['real estate','property','developer'])
    finance = any(k in industry for k in ['finance','investment','asset management','family office'])

    # International capital movement signals
    international_words = ['international','global','worldwide','overseas investment','global expansion','international relocation']
    international = any(k in text for k in international_words) or any(cc in location for cc in PRIORITY_COUNTRIES)

    in_priority_city = any(city in (location or '') for city in PRIORITY_CITIES)

    return {
        'founder_role': founder_role,
        'raised_funding': raised_funding,
        'exit_event': exit_event,
        'real_estate': real_estate,
        'finance': finance,
        'international': international or in_priority_city,
    }
