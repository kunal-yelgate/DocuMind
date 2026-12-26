# WiseFlow

WiseFlow is a local-first, transparent multimodal document RAG platform for legal-document research.

## Current status

This repository currently contains the monorepo foundation:

- Next.js and TypeScript web workspace
- FastAPI API with `/api/v1/health` and `/api/v1/ready`
- Typed environment settings
- PostgreSQL, Redis, Qdrant, and MinIO Compose services
- Infrastructure client factories
- Alembic migration setup
- Python and frontend test/lint/type-check commands

Document ingestion, retrieval, chat, and evaluation workflows are planned and not implemented yet.

## Project layout

```text
wiseflow/
├── apps/web/         Next.js web application
├── backend/api/      FastAPI application and API tests
├── backend/worker/   Planned background worker
├── packages/         Planned shared parser, provider, and RAG modules
├── evaluation/       Planned datasets, metrics, and reports
├── infrastructure/   Planned deployment and operations assets
├── tests/            Planned cross-component and security tests
├── docs/             Product and implementation documentation
├── docker-compose.yml
├── .env.example
├── package.json
└── pyproject.toml
```

## Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- Docker with Docker Compose
- npm 10 or newer

## Setup

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
npm install
docker compose up -d postgres redis qdrant minio
```

## Run

```powershell
uvicorn backend.api.app.main:app --reload --host 127.0.0.1 --port 8000
npm run dev:web
```

The API uses `http://127.0.0.1:8000`; the web app uses `http://localhost:3000`.

## Environment variables

Copy `.env.example` to `.env`. Required local infrastructure variables are:

| Variable | Purpose |
|---|---|
| `APP_ENV`, `APP_NAME`, `DEBUG` | Application metadata and runtime mode |
| `API_HOST`, `API_PORT`, `CORS_ORIGINS` | API binding and browser access |
| `DATABASE_URL` | PostgreSQL SQLAlchemy connection |
| `REDIS_URL` | Redis queue/cache connection |
| `QDRANT_URL`, `QDRANT_API_KEY` | Qdrant connection |
| `S3_ENDPOINT_URL`, `S3_REGION`, `S3_BUCKET_NAME` | Object storage connection |
| `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` | Object storage credentials |
| `NEXT_PUBLIC_API_BASE_URL` | Browser-visible API base URL |

Hosted provider variables are optional until provider adapters are implemented:

- `LLM_PROVIDER`
- `GEMINI_API_KEY`, `GEMINI_MODEL`
- `GROQ_API_KEY`, `GROQ_MODEL`
- `OLLAMA_BASE_URL`, `OLLAMA_MODEL`
- `EMBEDDING_MODEL`, `EMBEDDING_REVISION`, `EMBEDDING_DIMENSIONS`

Never commit `.env` or real credentials.

## Verification

```powershell
npm run test:python
npm run lint:python
npm run format:python
npm run typecheck:python
npm run lint:web
npm run typecheck:web
npm run build:web
```
