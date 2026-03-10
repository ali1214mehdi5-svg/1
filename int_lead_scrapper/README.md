International Investor Prospect Discovery Engine

Purpose
- Identify potential overseas investors interested in Canadian real estate using only publicly available professional information and company data.
- No scraping of private contact details (emails/phones). Only metadata from public profiles/news/company directories.

Tech Stack
- Python
- FastAPI
- PostgreSQL
- Docker / docker-compose
- Pandas, Requests, BeautifulSoup4 (limited public page parsing)
- APScheduler (daily scans)

Project Structure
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
  - api/
    - server.py

Environment
- Copy .env.example to .env and set keys as needed.
  - DATABASE_URL=postgresql://postgres:postgres@db:5432/investors
  - NEWSAPI_KEY= (optional)
  - OPEN_CORPORATES_API_KEY= (optional)
  - LINKEDIN_PROFILE_URLS=https://www.linkedin.com/in/... , ...

Local Setup (without Docker)
1) Python 3.10+
2) pip install -r requirements.txt
3) Start Postgres locally or via Docker (see docker compose below). Default DSN: postgresql://postgres:postgres@localhost:5432/investors
4) Initialize and run the pipeline:
   python -m investor_engine.pipeline.run_pipeline
5) Run the API server:
   uvicorn investor_engine.api.server:app --reload --port 8000

Docker Compose (recommended)
- docker compose up --build
- API: http://localhost:8000
  - GET /prospects
  - GET /top-investors
  - POST /run-scan

Scoring Model
- +3 title contains Founder
- +3 title contains CEO
- +3 title contains Investor
- +2 industry contains Real Estate/Property
- +2 industry contains Finance/Investment
- +1 location in {Mumbai, Delhi, Dubai, Singapore, Hong Kong}
- +2 mentions global/international in title/company
- Score capped to 10

Outputs
- output/detected_prospects.csv
- output/detected_prospects.json
- Database records in prospects table

Scheduling
- API starts a daily cron job (02:00 UTC) via APScheduler to run the pipeline.

Notes
- Collectors respect public data usage:
  - company_directory: OpenCorporates API
  - news_search: NewsAPI (if key present)
  - linkedin_public: pulls only OG/meta tags and obvious page headers; no private contacts
- Extend collectors for startup databases (e.g., Crunchbase) by adding a new collector using their official API.
