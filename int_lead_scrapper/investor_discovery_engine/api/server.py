from __future__ import annotations

import threading
import os
import pandas as pd
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel
from apscheduler.schedulers.background import BackgroundScheduler

# Only import pipeline (NO database imports anywhere)
from investor_discovery_engine.pipeline.run_pipeline import run_pipeline


app = FastAPI(
    title="Global Investor Discovery Engine",
    version="1.0",
    description="CSV-based investor discovery API (no database required)"
)


OUTPUT_FILE = "output/investors.csv"


class InvestorOut(BaseModel):
    id: int | None = None
    name: str | None = ""
    title: str | None = ""
    company: str | None = ""
    industry: str | None = ""
    location: str | None = ""
    funding_signal: bool | None = False
    international_signal: bool | None = False
    score: int | None = 0
    source_url: str | None = ""


def load_investors():
    """
    Load investors safely from CSV file.
    """
    if not os.path.exists(OUTPUT_FILE):
        print("No investor CSV found yet.")
        return []

    try:
        df = pd.read_csv(OUTPUT_FILE)

        if df.empty:
            return []

        df = df.fillna("")

        return df.to_dict(orient="records")

    except Exception as e:
        print("Error loading investors:", e)
        return []


@app.on_event("startup")
def on_startup():
    print("API started (CSV mode, database disabled)")

    # Prevent duplicate schedulers if reload mode is used
    if not hasattr(app.state, "scheduler"):
        scheduler = BackgroundScheduler()

        # Run discovery daily at 02:00
        scheduler.add_job(run_pipeline, "cron", hour=2, minute=0)

        scheduler.start()
        app.state.scheduler = scheduler


@app.get("/investors", response_model=List[InvestorOut])
def get_investors(limit: int = 200):
    data = load_investors()
    return data[:limit]


@app.get("/high_probability", response_model=List[InvestorOut])
def high_probability():
    data = load_investors()
    return [x for x in data if int(x.get("score", 0)) >= 7]


@app.post("/run-scan")
def run_scan():
    """
    Manually trigger the discovery pipeline.
    """
    thread = threading.Thread(target=run_pipeline, daemon=True)
    thread.start()

    return {"status": "pipeline started"}