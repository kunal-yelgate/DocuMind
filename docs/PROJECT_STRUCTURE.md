# Project structure

## Current foundation

- `apps/web/`: Next.js TypeScript web workspace.
- `backend/api/`: FastAPI API, settings, infrastructure adapters, middleware, migrations, and API tests.
- `backend/worker/`: reserved for background document-processing jobs.
- `packages/`: reserved for reusable domain and provider modules.
- `evaluation/`: reserved for versioned datasets and experiment reports.
- `infrastructure/`: reserved for deployment and operations assets.
- `tests/`: reserved for cross-component integration and security tests.
- `docs/`: source-of-truth product and engineering documentation.

## Current data flow

```text
Browser
  -> apps/web/src/lib/api.ts
  -> /api/v1/health or /api/v1/ready
  -> backend/api/app/api/router.py
  -> health route
```

The `/ready` route checks PostgreSQL, Redis, Qdrant, and S3-compatible object storage when the API is running.

## Planned modules

The following modules are not implemented yet:

- authentication and workspace authorization
- document upload and immutable versions
- PDF/OCR parsing
- heading-aware chunking
- embeddings and vector indexing
- retrieval, MMR, RRF, and answer generation
- citations and evaluation

Implement features in the order defined by [PLAN.md](PLAN.md).
