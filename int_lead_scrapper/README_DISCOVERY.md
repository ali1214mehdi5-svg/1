Global Investor Discovery Engine

Purpose
- Identify global founders and owners likely to invest in Canadian real estate using ONLY public data: corporate registries, company filings, startup funding announcements, press releases, investment news, open business directories.
- No bypass of authentication. No scraping of private contact information.

Stack
- Python, FastAPI, PostgreSQL, Pandas, Requests, BeautifulSoup, Docker

Project Structure
- investor_discovery_engine/
  - collectors/
    - corporate_registry_collector.py
    - funding_news_collector.py
    - startup_database_collector.py
  - analysis/
    - wealth_signals.py
    - investor_scoring.py
  - database/
    - models.py
    - db.py
  - pipeline/
    - run_pipeline.py
  - api/
    - server.py

Setup
1) Python 3.10+
2) pip install -r requirements.txt
3) Ensure PostgreSQL is running and DATABASE_URL is set (default: postgresql://postgres:postgres@localhost:5432/investor_discovery)
4) Run pipeline once:
   python -m investor_discovery_engine.pipeline.run_pipeline
5) Run API:
   uvicorn investor_discovery_engine.api.server:app --reload --port 8000

Docker Compose (discovery)
- docker compose -f docker-compose.discovery.yml up --build
- API served at http://localhost:8010

API Endpoints
- GET /investors
- GET /high_probability
- POST /run-scan

Outputs
- output/investors.csv
- output/investors.json

Notes
- CorporateRegistryCollector uses OpenCorporates public API (optional API key) to collect public company/officer metadata.
- FundingNewsCollector parses public RSS feeds (TechCrunch funding, PR Newswire) and applies heuristics to extract fields.
- StartupDatabaseCollector is a placeholder for integrating public startup DB APIs; returns empty if no key.
- Scoring:
  +4 founder/owner
  +3 company raised funding
  +2 real estate industry
  +2 finance industry
  +2 operates internationally (mentions)
  +2 located in {Mumbai, Delhi, Bangalore, Dubai, Singapore, Hong Kong}
  Score 0-10; >=7 high, 4-6 moderate, else low
