International Investor Prospect Discovery Engine

Purpose
- Identify potential overseas investors interested in Canadian real estate using only publicly available professional and company information. No private contact info (emails/phones) is collected.

Tech stack
- Python 3.10+
- FastAPI
- PostgreSQL (via Docker Compose)
- SQLAlchemy
- Pandas
- Requests
- Playwright (optional; for public page parsing only)
- OpenAI API (optional; enrich scoring)
- Docker + Docker Compose

Project structure
- investor_engine/
  - collectors/
    - linkedin_public.py
    - company_directory.py
    - news_search.py
  - scoring/
    - investor_score.py
  - database/
    - models.py
    - db.py
  - pipeline/
    - run_pipeline.py
    - schedule_daily.py
  - api/
    - server.py
  - output/ (created at runtime)
  - requirements.txt
  - Dockerfile
  - docker-compose.yaml

Environment
- DATABASE_URL (e.g., postgresql+psycopg2://postgres:postgres@db:5432/investors)
- NEWS_API_KEY (optional, for news_search collector using NewsAPI)
- OPENAI_API_KEY (optional, for LLM-assisted scoring enrichment)

Local setup
1) Create and activate a virtual environment
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1

2) Install requirements
   pip install -r requirements.txt

3) Start Postgres with Docker Compose
   docker compose up -d db

4) Initialize database (tables auto-created on first run)

5) Run pipeline once (collect, score, store, export CSV/JSON)
   python -m investor_engine.pipeline.run_pipeline

6) Run API server (FastAPI)
   uvicorn investor_engine.api.server:app --host 0.0.0.0 --port 8000 --reload
   Open http://localhost:8000/docs for interactive docs

Docker Compose (API + DB + Daily Scheduler)
- Build + start all:
  docker compose up -d --build
- Services:
  - db: PostgreSQL (port 5432)
  - api: FastAPI (port 8000)
  - scheduler: runs pipeline daily via cron (at 02:00 UTC)

Scheduling
- A simple APScheduler-based daily job is provided in schedule_daily.py.
- In Docker, a dedicated scheduler service runs the daily scan.

Data policy
- Only public professional data is collected: name, title, company, location, industry, profile_url, source.
- No scraping of private contact info (emails, phones).

Outputs
- investor_engine/output/prospects.csv
- investor_engine/output/prospects.json

Notes
- Collectors are modular and can be extended to integrate additional public sources (e.g., Crunchbase/OECD APIs subject to ToS).
- If API keys are missing, collectors will return a small synthetic dataset for demonstration to ensure the end-to-end system still runs.
