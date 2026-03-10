from __future__ import annotations

import threading
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from apscheduler.schedulers.background import BackgroundScheduler

from investor_engine.pipeline.run_pipeline import run_pipeline
from investor_engine.database.db import fetch_prospects, fetch_top_investors, init_db


app = FastAPI(title='International Investor Prospect Discovery Engine', version='1.0')


class ProspectOut(BaseModel):
    id: int | None = None
    name: str
    title: str | None = ''
    company: str | None = ''
    location: str | None = ''
    industry: str | None = ''
    profile_url: str | None = ''
    source: str | None = ''
    score: int | None = 0
    tags: str | None = ''


@app.on_event('startup')
def on_startup():
    init_db()
    # Schedule daily scans at 02:00 UTC
    scheduler = BackgroundScheduler()
    scheduler.add_job(lambda: run_pipeline(), 'cron', hour=2, minute=0)
    scheduler.start()
    app.state.scheduler = scheduler


@app.get('/prospects', response_model=List[ProspectOut])
def get_prospects(limit: int = 100):
    rows = fetch_prospects(limit=limit)
    return rows


@app.get('/top-investors', response_model=List[ProspectOut])
def top_investors(percentile: float = 0.95):
    if not (0 < percentile <= 1):
        raise HTTPException(status_code=400, detail='percentile must be in (0,1]')
    rows = fetch_top_investors(percentile=percentile)
    return rows


@app.post('/run-scan')
def run_scan():
    # Run pipeline in background thread
    t = threading.Thread(target=run_pipeline, daemon=True)
    t.start()
    return {'status': 'started'}
