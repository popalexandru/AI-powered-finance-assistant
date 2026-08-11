# AI-Powered Finance Assistant

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-Ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)

An AI-engineering portfolio project for a personal finance assistant that turns financial records into trustworthy, grounded insights.

The project is deliberately designed as a hybrid system:

- **Deterministic code and SQL** calculate financial facts.
- **LLMs** explain those facts, generate structured insights, and select from safe tools.
- **Retrieval** will be introduced only for document questions where semantic search adds real value.

The goal is not a chatbot over a database. It is a production-minded AI system with reliable data, safe tool use, evaluation, observability, and privacy-aware design.

## Why this architecture?

An LLM should not calculate a user's monthly spending when the application can calculate it exactly. Instead, the system will provide the model with verified context such as spending totals, category changes, and recurring expenses; the model's job is interpretation.

```mermaid
flowchart TD
    U["User"] --> API["FastAPI"]
    API --> F["Finance services"]
    F --> DB[("PostgreSQL")]
    API --> AI["AI service"]
    AI --> LLM["LLM"]
    AI --> TOOLS["Deterministic finance tools"]
    TOOLS --> F
    AI --> R["Retrieval — when justified"]
    R --> V[("Vector store")]
```

## Current status

**Phase 1 — FastAPI AI Backend Foundation** is complete.

Implemented:

- FastAPI application factory and `GET /health`
- Validated environment-based configuration with Pydantic Settings
- JSON structured request logs
- Request correlation via `X-Request-ID`
- Stable public error contract for expected application failures
- Async API tests and Ruff linting
- Reproducible dependency lockfile with `uv`

Not implemented yet: transaction ingestion, PostgreSQL persistence, authentication, LLM calls, agents, retrieval, or financial recommendations.

## Quick start

### Prerequisites

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

### Run locally

```bash
git clone https://github.com/popalexandru/AI-powered-finance-assistant.git
cd AI-powered-finance-assistant
cp .env.example .env
uv run uvicorn finance_ai.main:app --reload
```

The API is available at [http://127.0.0.1:8000](http://127.0.0.1:8000). If port 8000 is occupied, use `--port 8001`.

Verify the service:

```bash
curl http://127.0.0.1:8000/health
```

```json
{
  "status": "ok",
  "service": "finance-ai-platform"
}
```

### Quality checks

```bash
uv run ruff check .
uv run pytest
```

## Configuration

Copy `.env.example` to `.env`. The local `.env` file is ignored by Git.

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Deployment environment, such as `development` |
| `LOG_LEVEL` | Minimum log level, such as `INFO` |
| `DATABASE_URL` | PostgreSQL connection string; validated now and used when persistence is added |

## API conventions

Each response includes an `X-Request-ID` header. Use it to correlate client reports with server-side JSON logs.

Expected application errors follow this contract:

```json
{
  "error": {
    "code": "duplicate_transaction",
    "message": "Transaction exists",
    "request_id": "5f6a6f3f-51be-4f3a-9df6-3b6a7d02d0e7"
  }
}
```

Logs intentionally exclude request bodies and headers, which is important when requests may contain sensitive financial information.

## Roadmap

| Phase | Focus | Status |
| --- | --- | --- |
| 1 | FastAPI foundation, configuration, logging, tests | Complete |
| 2 | CSV/bank-statement ingestion, normalization, deduplication, PostgreSQL | Next |
| 3 | Deterministic financial analytics tools | Planned |
| 4 | LLM integration with structured outputs | Planned |
| 5 | Grounded AI financial analyst | Planned |
| 6 | LLM tool calling | Planned |
| 7 | Agentic workflow | Planned |
| 8 | Document retrieval, embeddings, vector search | Planned—only if justified |
| 9 | Evaluation dataset and regression testing | Planned |
| 10 | Production AI engineering: security, deployment, telemetry, cost controls | Planned |

## Engineering principles

- **Ground facts in data.** Financial calculations are deterministic and tested before an LLM sees them.
- **Validate boundaries.** External input and LLM output are structured and validated.
- **Prefer fundamentals.** Frameworks are considered only after the underlying concepts are understood.
- **Treat privacy as a feature.** Financial records, logs, prompts, tools, and uploaded documents all have security implications.
- **Measure AI behavior.** Tool selection, groundedness, correctness, latency, and cost require evaluation and observability.

## Project structure

```text
src/finance_ai/
├── core/
│   ├── config.py       # validated configuration
│   ├── errors.py       # safe, explicit application errors
│   └── logging.py      # structured operational logs
└── main.py             # application factory and HTTP boundary
tests/
├── test_errors.py
└── test_health.py
```

## Development approach

This project is built in small, reviewable vertical slices. Each major phase includes implementation, tests, architectural reflection, and a focused Git commit so that the repository tells a clear engineering story.

## License

No license has been selected yet.
