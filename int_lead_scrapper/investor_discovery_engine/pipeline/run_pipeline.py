from __future__ import annotations

import os
from typing import List, Dict
import pandas as pd

from investor_discovery_engine.collectors import (
    FundingNewsCollector,
    ExitsCollector,
    StartupDatabaseCollector
)

from investor_discovery_engine.analysis.investor_scoring import investor_score
from investor_discovery_engine.analysis.wealth_signals import detect_signals


essential_cols = ["name", "title", "company", "industry", "location", "source_url"]


def run_pipeline() -> pd.DataFrame:
    print("Running investor discovery pipeline...")

    print("Collecting funding news data...")
    news = FundingNewsCollector()
    news_recs = news.collect()

    print("Collecting exit events data...")
    exits = ExitsCollector()
    exit_recs = exits.collect()

    print("Collecting startup database data...")
    sdb = StartupDatabaseCollector()
    sdb_recs = sdb.collect()

    news_norm: List[Dict] = []
    for r in news_recs:
        news_norm.append({
            "name": r.get("founder_name", "") or r.get("company", ""),
            "title": "Founder" if r.get("founder_name") else "Company",
            "company": r.get("company", ""),
            "industry": r.get("industry", ""),
            "location": r.get("location", ""),
            "source_url": r.get("source_url", "")
        })

    # Normalize exit events
    exits_norm: List[Dict] = []
    for r in exit_recs:
        exits_norm.append({
            "name": r.get("founder_name", "") or r.get("company", ""),
            "title": "Founder" if r.get("founder_name") else "Company",
            "company": r.get("company", ""),
            "industry": r.get("industry", ""),
            "location": r.get("location", ""),
            "source_url": r.get("source_url", "")
        })

    # If StartupDatabaseCollector already returns normalized data
    sdb_norm: List[Dict] = sdb_recs if isinstance(sdb_recs, list) else []

    all_recs = news_norm + exits_norm + sdb_norm

    if not all_recs:
        print("No records collected.")
        return pd.DataFrame(columns=essential_cols + ["funding_signal", "international_signal", "score"])

    df = pd.DataFrame.from_records(all_recs)

    for col in essential_cols:
        if col not in df.columns:
            df[col] = ""

    df = df.fillna("")

    print("Removing duplicates...")
    df["uniq"] = (
        df["name"].str.lower()
        + "|"
        + df["company"].str.lower()
        + "|"
        + df["source_url"].str.lower()
    )

    df = df.drop_duplicates(subset=["uniq"]).drop(columns=["uniq"])

    print("Scoring investors...")

    sigs = df.apply(lambda r: detect_signals(r.to_dict()), axis=1)

    df["funding_signal"] = sigs.apply(lambda s: bool(s.get("raised_funding")))
    df["international_signal"] = sigs.apply(lambda s: bool(s.get("international")))

    df["score"] = df.apply(lambda r: investor_score(r.to_dict()), axis=1)

    # Save outputs
    os.makedirs("output", exist_ok=True)

    csv_path = os.path.join("output", "investors.csv")
    json_path = os.path.join("output", "investors.json")

    df.to_csv(csv_path, index=False)
    df.to_json(json_path, orient="records")

    print("Saved outputs:")
    print(csv_path)
    print(json_path)

    return df


if __name__ == "__main__":
    run_pipeline()