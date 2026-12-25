# Project structure: a beginner's guide

This guide explains where code belongs, how the parts fit together, and what
you can accurately say about the project's current state. It describes the
repository as it exists now; folders labeled **planned** are design
destinations, not finished features.

## Start with the big picture

WiseFlow is being built to let someone upload documents, ask questions about
them, and get answers linked to source evidence. Think of the system as four
parts:

1. **Web app** — the screens a person uses.
2. **API** — accepts requests and coordinates application work.
3. **Document and search services** — planned code to read files, find useful
   passages, and prepare grounded answers.
4. **Data and local services** — store records and files, and support search
   and background work.

The code currently provides a starter foundation, not the complete document
question-answering product. The document pipeline and chat are future work.

## Find your way around

```text
wiseflow/
├── apps/web/         Web application (Next.js and TypeScript)
├── backend/api/      HTTP API (Python and FastAPI)
├── backend/worker/   Planned background-job process
├── packages/         Planned reusable Python building blocks
├── evaluation/       Planned datasets and quality measurements
├── infrastructure/   Deployment, containers, monitoring, and scripts
├── tests/            Planned shared integration, end-to-end, and security tests
├── docs/             Explanations, architecture, plans, and operating guides
├── docker-compose.yml Local database, queue, vector search, and file storage
├── .env.example      Local configuration template; put real secrets in .env
├── package.json      JavaScript workspace commands
└── pyproject.toml    Python dependencies and tool configuration
```

| Folder | What belongs here | Current state |
| --- | --- | --- |
| `apps/web/` | The user interface. `src/app/` contains Next.js pages and layout; `src/lib/` contains shared browser-side helpers; `src/features/` is where feature-specific screens and code will go. | Minimal home page, layout, and API helper. Feature folders are not implemented yet. |
| `backend/api/` | The FastAPI service: routes, settings, middleware, service connections, migrations, and API tests. | Starter API with health/readiness checks and local-service client setup. |
| `backend/worker/` | Long-running jobs such as document parsing and indexing, separate from short HTTP requests. | Planned; no worker implementation yet. |
| `backend/evaluation-worker/` | A possible separate process for longer evaluation runs. | Planned; no worker implementation yet. |
| `packages/` | Reusable Python capabilities that should not be tied to one API route: database code, file parsers, provider adapters, RAG logic, and shared types. | Planned; the folders are mostly empty. |
| `evaluation/` | Test questions and documents, experiment settings, metrics, and reports for measuring RAG quality. | Planned; no evaluation workflow yet. |
| `tests/` | Tests spanning multiple components, including integration, end-to-end, and security tests. | Planned; current API tests live under `backend/api/tests/`. |
| `infrastructure/` | Deployment configuration, container assets, monitoring, and operational scripts. | Organization reserved for future infrastructure work. |
| `docs/` | Project explanation and instructions. | Contains the project plan, target architecture, implementation guidance, and this tour. |

## Understand the backend folders

The API's Python code lives in `backend/api/app/`:

| Folder | Plain-language purpose |
| --- | --- |
| `api/routes/` | HTTP endpoints: the doors through which the web app talks to the backend. |
| `core/` | Shared application setup such as configuration, logging, and standard errors. |
| `middleware/` | Code that runs around requests, such as adding request IDs. |
| `infrastructure/` | Connections to outside systems: PostgreSQL, Redis, Qdrant, and S3-compatible file storage. |
| `domain/` | **Planned:** the core concepts and rules of the product, independent of web frameworks and vendors. |
| `modules/` | **Planned:** workflows that coordinate actions such as ingestion, retrieval, and answer generation. |
| `repositories/` | **Planned:** the product-facing interface for saving and loading records. |
| `schemas/` | **Planned:** structured shapes for API data and other validated data. |
| `workers/` | **Planned:** background job behavior used by a worker process. |

Related backend locations:

- `backend/api/alembic/versions/` contains database migrations: versioned
  instructions to change the database schema.
- `backend/api/tests/` contains tests for the API foundation.
- `backend/api/alembic.ini` configures the migration tool.

## Follow a request through code that exists today

For a simple example, the web app can ask the API if it is alive:

```text
Browser helper
  apps/web/src/lib/api.ts
        -> GET /api/v1/health
API router
  backend/api/app/api/router.py
        -> health route
  backend/api/app/api/routes/health.py
        -> returns {"status": "ok"}
```

The backend starts in `backend/api/app/main.py`. It loads settings, prepares
connections to configured local services, installs middleware, and registers
the API routes. The `/ready` endpoint checks whether those services are
reachable; `/health` only reports whether the API process is responding.

## The planned document journey

This is the product's intended flow, **not an implemented feature yet**:

```text
Person -> Web app -> API -> Background worker
                              -> Read and split document into passages
                              -> Save document data and files
                              -> Index passages for text/vector search
Person <- Web app <- API <- Search evidence -> Generate cited answer
```

In the target design, PostgreSQL stores durable application records, object
storage keeps original files, Qdrant supports vector search, and Redis/Celery
supports background jobs. The `docker-compose.yml` file provides local
services; their presence does not mean document ingestion or search has been
implemented.

## Where should I make a change?

- **Change a page or the web layout:** start in `apps/web/src/app/`.
- **Add a browser-side API call:** look at `apps/web/src/lib/api.ts`.
- **Add or change an HTTP endpoint:** start in `backend/api/app/api/routes/`,
  then register the route in `backend/api/app/api/router.py`.
- **Change application configuration:** update
  `backend/api/app/core/config.py` and the documented template `.env.example`
  together when a new setting is needed.
- **Change how the API connects to a service:** look in
  `backend/api/app/infrastructure/`.
- **Change the database schema:** add a versioned migration under
  `backend/api/alembic/versions/` and test it.
- **Add backend API tests:** use `backend/api/tests/`. Add broader integration
  tests under `tests/` when that suite is introduced.
- **Work on document parsing, retrieval, or chat:** first confirm the product
  plan and architecture, then implement the missing feature in a suitable
  module. A planned folder is not an implementation.

## A sensible reading order

1. `README.md` — what the project is and how to run the foundation.
2. `docs/PROJECT_STRUCTURE.md` — this folder tour.
3. `docs/PLAN.md` — what product features are intended and in what order.
4. `docs/ARCHITECTURE.md` — how the future system is meant to fit together.
5. `backend/api/app/main.py` — how the API starts.
6. `backend/api/app/api/router.py` and `backend/api/app/api/routes/health.py`
   — how a request reaches an endpoint.
7. `apps/web/src/app/page.tsx` — the current web page.

`docs/PHASE0_ASSESSMENT.md` is a historical snapshot from before the current
starter code was added. Its statements about the repository having no
application code are out of date; use the README and this guide for the current
status.

## Explain it in an interview

> “WiseFlow is a document-intelligence project designed to answer questions
> from uploaded documents with traceable evidence. It is organized as a
> Next.js frontend and a Python FastAPI backend, with a modular design for
> document processing and retrieval and separate infrastructure adapters.
> Right now, I have the application foundation in place: a minimal web app,
> API health and readiness endpoints, configuration, local service
> connections, and API tests. The ingestion, search, and cited-answer
> workflows are planned next, so I describe those as the target design rather
> than finished features.”

That last distinction matters: it shows you understand both the architecture
and the actual state of the code.
