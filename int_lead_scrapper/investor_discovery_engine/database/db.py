from __future__ import annotations

import os
from typing import List, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor

DDL = """
CREATE TABLE IF NOT EXISTS investors (
    id SERIAL PRIMARY KEY,
    name TEXT,
    title TEXT,
    company TEXT,
    industry TEXT,
    location TEXT,
    funding_signal BOOLEAN DEFAULT FALSE,
    international_signal BOOLEAN DEFAULT FALSE,
    score INT DEFAULT 0,
    source_url TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW()),
    UNIQUE (name, company, source_url)
);
"""


def get_db_conn():
    dsn = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/investor_discovery')
    return psycopg2.connect(dsn)


def init_db():
    conn = get_db_conn()
    with conn.cursor() as cur:
        cur.execute(DDL)
        conn.commit()
    conn.close()


def upsert_investors(rows: List[Dict[str, Any]]) -> int:
    if not rows:
        return 0
    conn = get_db_conn()
    inserted = 0
    with conn.cursor() as cur:
        for r in rows:
            cur.execute(
                """
                INSERT INTO investors (name, title, company, industry, location, funding_signal, international_signal, score, source_url)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (name, company, source_url)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    industry = EXCLUDED.industry,
                    location = EXCLUDED.location,
                    funding_signal = EXCLUDED.funding_signal,
                    international_signal = EXCLUDED.international_signal,
                    score = GREATEST(investors.score, EXCLUDED.score)
                ;
                """,
                (
                    r.get('name',''), r.get('title',''), r.get('company',''), r.get('industry',''), r.get('location',''),
                    bool(r.get('funding_signal', False)), bool(r.get('international_signal', False)), int(r.get('score',0)), r.get('source_url','')
                )
            )
            inserted += 1
        conn.commit()
    conn.close()
    return inserted


def fetch_investors(limit: int = 200) -> List[Dict[str, Any]]:
    conn = get_db_conn()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT * FROM investors ORDER BY score DESC, created_at DESC LIMIT %s", (limit,))
        rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_high_probability() -> List[Dict[str, Any]]:
    conn = get_db_conn()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT * FROM investors WHERE score >= 7 ORDER BY score DESC, created_at DESC")
        rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
