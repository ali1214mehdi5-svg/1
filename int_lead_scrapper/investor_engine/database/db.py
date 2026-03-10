from __future__ import annotations

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any

DDL = """
CREATE TABLE IF NOT EXISTS prospects (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    title TEXT,
    company TEXT,
    location TEXT,
    industry TEXT,
    profile_url TEXT,
    source TEXT,
    score INT DEFAULT 0,
    tags TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW()),
    UNIQUE (name, company, profile_url)
);
"""


def get_db_conn():
    dsn = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/investors')
    conn = psycopg2.connect(dsn)
    return conn


def init_db():
    conn = get_db_conn()
    with conn.cursor() as cur:
        cur.execute(DDL)
        conn.commit()
    conn.close()


def upsert_prospects(rows: List[Dict[str, Any]]):
    if not rows:
        return 0
    conn = get_db_conn()
    inserted = 0
    with conn.cursor() as cur:
        for r in rows:
            cur.execute(
                """
                INSERT INTO prospects (name, title, company, location, industry, profile_url, source, score, tags)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (name, company, profile_url) DO UPDATE
                SET title = EXCLUDED.title,
                    company = EXCLUDED.company,
                    location = EXCLUDED.location,
                    industry = EXCLUDED.industry,
                    source = EXCLUDED.source,
                    score = GREATEST(prospects.score, EXCLUDED.score),
                    tags = EXCLUDED.tags
                ;
                """,
                (
                    r.get('name',''), r.get('title',''), r.get('company',''), r.get('location',''),
                    r.get('industry',''), r.get('profile_url',''), r.get('source',''), int(r.get('score',0)), ','.join(r.get('tags',[]))
                )
            )
            inserted += 1
        conn.commit()
    conn.close()
    return inserted


def fetch_prospects(limit: int = 100) -> List[Dict[str, Any]]:
    conn = get_db_conn()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT * FROM prospects ORDER BY score DESC, created_at DESC LIMIT %s", (limit,))
        rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def fetch_top_investors(percentile: float = 0.95) -> List[Dict[str, Any]]:
    conn = get_db_conn()
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SELECT percentile_cont(%s) WITHIN GROUP (ORDER BY score) AS p FROM prospects", (percentile,))
        p = cur.fetchone()['p'] or 0
        cur.execute("SELECT * FROM prospects WHERE score >= %s ORDER BY score DESC, created_at DESC", (p,))
        rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
