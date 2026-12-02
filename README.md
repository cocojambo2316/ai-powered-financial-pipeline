# AI-Powered Financial Data Pipeline (Data Quality & Incident RCA)

> **Status:** Active Development | Bachelor's Thesis Project @ SGH Warsaw School of Economics (Quantitative Methods in Economics & Information Systems - MIESI)

An ELT pipeline for financial market data with an **LLM-driven Root-Cause Analysis (RCA)** step: when a run fails, the traceback is sent to the Gemini API, which returns the likely root cause, an error category and suggested fix steps. The long-term goal is to reduce **Data Downtime** in financial data pipelines; a dbt layer with data quality tests is planned.

---

## 🏗 Architecture

```text
[ Twelve Data API (OHLCV stock candles) ]
                  │
                  ▼  Async extraction (httpx, retries with exponential backoff)
        [ PostgreSQL: raw.stock_prices ]
                  │
                  ▼  dbt staging models & data quality tests (planned)
        [ Analytics marts (planned) ]

  On failure:
  [ Traceback ] ──► [ Gemini API: RCA agent ] ──► [ RCA report: root cause · error category · fix ]
```

## ✅ What is implemented

- **Extraction:** an asynchronous base API client (`httpx.AsyncClient` with HTTP connection pooling and timeouts) with **retries and exponential backoff** (`tenacity`: up to 5 attempts, 2–10 s waits). `StockClient` downloads daily OHLCV candles from the Twelve Data API, handles API-level errors and empty responses, and adds the ticker to each record.
- **Loading:** `PostgresLoader` creates a `raw` schema if needed and appends the records to `raw.stock_prices` with pandas + SQLAlchemy.
- **AI root-cause analysis:** if the run fails, `main.py` passes the traceback to `analyze_pipeline_failure()`, which asks Gemini for a short RCA in a fixed format: **Root Cause**, **Error Category** (Network / Rate Limit / Database / Schema Drift / Authentication) and **Actionable Fix**. The report is a hypothesis for an engineer to confirm, not an automatic fix.
- **Local infrastructure:** `docker-compose.yml` runs PostgreSQL 15 and pgAdmin.

## 🛠 Tech Stack

- **Language:** Python 3.11+ (asyncio)
- **Extraction:** httpx, tenacity
- **Loading & storage:** pandas, SQLAlchemy, PostgreSQL 15
- **AI / Observability:** Gemini API (`google-genai`)
- **Infrastructure:** Docker Compose (PostgreSQL, pgAdmin)
- **Planned:** dbt-core (staging models, data quality tests), scheduled orchestration

## 📂 Project Structure

```bash
├── config/
│   └── settings.py               # Pipeline configuration (planned)
├── dags/
│   └── financial_pipeline_dag.py # Orchestration of scheduled runs (planned)
├── dbt_project/
│   └── dbt_project.yml           # dbt models & data quality tests (planned)
├── src/
│   ├── extractors/
│   │   ├── base_client.py        # Async API client with retries and connection pooling
│   │   └── stock_client.py       # Twelve Data stock candles extractor
│   ├── loaders/
│   │   └── postgres_loader.py    # Load into PostgreSQL raw schema
│   └── observability/
│       ├── ai_debugger.py        # Gemini-based root-cause analysis
│       └── log_parser.py         # Structured log extraction (planned)
├── main.py                       # Pipeline entry point (extract → load, RCA on failure)
├── docker-compose.yml            # PostgreSQL + pgAdmin
├── Dockerfile                    # Pipeline image (planned)
├── requirements.txt
└── README.md
```

## ▶️ Run locally

```bash
docker compose up -d                 # start PostgreSQL and pgAdmin
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_key" > .env # optional, enables AI root-cause analysis
python main.py
```

## 🚀 Roadmap

- [x] Thesis concept and architecture design.
- [x] Async extraction layer with retries (Twelve Data API).
- [x] Loading into PostgreSQL (raw schema).
- [x] LLM-assisted failure triage: traceback → Gemini RCA report.
- [ ] Idempotent loads (deduplication / upserts on symbol + datetime).
- [ ] Structured log capture (`log_parser.py`) and richer context for the RCA agent.
- [ ] dbt staging models and data quality tests.
- [ ] Containerized pipeline (`Dockerfile`) and scheduled orchestration.
- [ ] Evaluation: Data Downtime cost analysis and MTTR benchmark.

## 📄 Academic Context

This codebase serves as the empirical implementation for the thesis:

*„Automatyzacja zapewnienia jakości danych i analizy błędów w finansowych potokach danych z wykorzystaniem LLM”*

SGH Warsaw School of Economics.
