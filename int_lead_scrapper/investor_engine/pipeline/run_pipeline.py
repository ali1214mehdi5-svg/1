from __future__ import annotations

import os
import json
from typing import List, Dict
import pandas as pd

from investor_engine.collectors import LinkedInPublicCollector, CompanyDirectoryCollector, NewsSearchCollector
from investor_engine.scoring.investor_score import score_prospect, infer_tags
from investor_engine.database.db import init_db, upsert_prospects


PRIORITY_CITIES = ['Mumbai','Delhi','Dubai','Singapore','Hong Kong']


def normalize_records(records: List[Dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=['name','title','company','location','industry','profile_url','source'])
    df = pd.DataFrame.from_records(records)
    # Ensure required columns exist
    for col in ['name','title','company','location','industry','profile_url','source']:
        if col not in df.columns:
            df[col] = ''
    # Simple cleanup
    df = df.fillna('')
    return df[['name','title','company','location','industry','profile_url','source']]


def run_pipeline() -> pd.DataFrame:
    print('Initializing database (if needed)...')
    init_db()

    print('Running collectors...')
    recs: List[Dict] = []

    # Company directory collector
    cdir = CompanyDirectoryCollector()
    recs.extend(cdir.collect())

    # News collector (requires NEWSAPI_KEY)
    news = NewsSearchCollector()
    recs.extend(news.collect())

    # Public LinkedIn URLs (if provided in env)
    lin = LinkedInPublicCollector()
    recs.extend(lin.collect())

    print(f'Collected raw records: {len(recs)}')

    df = normalize_records(recs)

    if df.empty:
        print('No records to process')
        return df

    # Score + tag
    print('Scoring prospects...')
    df['score'] = df.apply(lambda r: score_prospect(r.to_dict()), axis=1)
    df['tags'] = df.apply(lambda r: infer_tags(r.to_dict()), axis=1)

    # Drop low-confidence entries (optional)
    df = df[df['score'] > 0]

    # Deduplicate
    print('Deduplicating...')
    df['uniq'] = (df['profile_url'].fillna('') + '|' + df['name'].fillna('') + '|' + df['company'].fillna('')).str.lower()
    df = df.drop_duplicates(subset=['uniq']).drop(columns=['uniq'])

    # Export
    os.makedirs('output', exist_ok=True)
    csv_path = os.path.join('output','detected_prospects.csv')
    json_path = os.path.join('output','detected_prospects.json')
    df.to_csv(csv_path, index=False)
    df.to_json(json_path, orient='records', lines=False)
    print('Saved outputs:', csv_path, json_path)

    # Store in DB
    print('Storing in database...')
    rows = df.to_dict(orient='records')
    upsert_prospects(rows)
    print('Database upsert complete. Rows:', len(rows))

    return df


if __name__ == '__main__':
    run_pipeline()
