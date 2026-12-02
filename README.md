# AI-Powered Financial Data Pipeline (Data Quality & Incident RCA)

> **Status:** Active Development | Bachelor's Thesis Project @ SGH Warsaw School of Economics (Quantitative Methods in Economics & Information Systems - MIESI)

An end-to-end containerized ELT data pipeline built to automate data quality assurance and streamline incident triage in financial market data streams. The system uses Python-based data validation (with a dbt layer planned) and an **LLM-driven Root-Cause Analysis (RCA)** engine to parse failure logs, isolate upstream anomalies, and minimize operational **Data Downtime**.

---

## 🏗 High-Level Architecture

```text
[ Financial Market APIs / Raw Feeds ]
                  │
                  ▼  (Python Ingestion / Idempotent Batch Loader)
        [ Staging Area: DuckDB / PostgreSQL ]
                  │
                  ▼  (dbt Transformations & Data Quality Assertions)
   ┌──────────────────────────────┐
   │ Success: Analytics Marts     │
   │ Failure: Error Logs Captured │
   └──────────────┬───────────────┘
                  │
                  ▼  (Incident Pipeline)
    [ Automated LLM-Driven RCA Agent ]
                  │
                  ▼
[ Structured Triage Report (JSON / Alerts) ]


🎯 Key Objectives & Business Problem
In production financial data environments, silent data degradation (schema shifts, null anomalies, duplicate transactions) leads to corrupted reporting and high remediation overhead.

Mitigating Data Downtime: Quantifying and minimizing the duration during which downstream analytical models or reports consume stale or corrupted data.

Deterministic DQ Testing: Enforcing strict schema contracts and integrity assertions (uniqueness, referential integrity, freshness, threshold validation) via dbt.

Automated Failure Remediation: In the event of pipeline interruption, raw logs and execution metadata are synthesized by an LLM-based agent to generate immediate, deterministic root-cause hypotheses, drastically lowering MTTR (Mean Time to Resolution).


🛠 Tech Stack
Orchestration & Containerization: Docker, Docker Compose

Data Ingestion & Scripting: Python 3.11+, Pandas / Polars

Data Transformation & Quality Tests: dbt-core (dbt tests, custom schema tests) (planned)

Analytical Storage / RDBMS: PostgreSQL / DuckDB

AI / Observability: LLM Agent (Structured JSON-schema logging, prompt-bound RCA, zero hallucinations guardrails)


## 📂 Project Structure

```bash
├── config/
│   └── settings.py              # Environment and pipeline configurations
├── dags/
│   └── financial_pipeline_dag.py # Pipeline orchestration and schedule definitions
├── dbt_project/
│   ├── models/
│   │   └── staging/             # Staging transformation models and views
│   ├── tests/                   # Custom data quality tests and schema assertions
│   └── dbt_project.yml          # dbt project and profile configurations
├── src/
│   ├── extractions/             # Market data extraction clients
│   │   ├── base_client.py
│   │   └── stock_client.py
│   ├── loaders/                 # Data loading and ingestion targets
│   │   └── postgres_loader.py
│   └── observability/           # Incident management & automated failure analysis
│       ├── ai_debugger.py       # LLM integration for log parsing and root-cause analysis
│       └── log_parser.py        # Pipeline log extraction and structuring
├── docker-compose.yml           # Container orchestration (Postgres, Pipeline, dbt)
├── Dockerfile                   # Pipeline application image specification
├── requirements.txt             # Python runtime dependencies
└── README.md

🚀 Development Roadmap
[x] Problem formulation, data architecture design, and academic thesis validation.

[] Extraction layer design for market data ingestion.

[ ] Staging and analytical mart modeling using dbt.

[ ] Pipeline assertion suite (dbt-expectations, custom integrity checks).

[ ] Incident management engine: log capture & LLM-assisted failure triage.

[ ] Quantitative business evaluation: Data Downtime cost analysis and MTTR benchmark.

📄 Academic Context
This codebase serves as the empirical implementation for the thesis:

“Automatyzacja zapewnienia jakości danych i analizy błędów w finansowych potokach danych z wykorzystaniem LLM”

SGH Warsaw School of Economics.
