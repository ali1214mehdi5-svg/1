# Simple production-ready Dockerfile for API
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# System deps for psycopg2 and lxml
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY investor_engine /app/investor_engine

EXPOSE 8000

ENV DATABASE_URL=postgresql://postgres:postgres@db:5432/investors

CMD ["uvicorn", "investor_engine.api.server:app", "--host", "0.0.0.0", "--port", "8000"]
