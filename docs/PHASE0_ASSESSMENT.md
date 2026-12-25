# Phase 0 Assessment

**Status:** Repository discovery complete

## Repository state

The repository is currently documentation-first. The working tree contains
`README.md`, `SECURITY.md`, and project documentation under `docs/`; no
frontend, backend, package manifest, lockfile, migration, test suite, or
container configuration is currently present.

Git's recorded baseline contains an initial implementation skeleton for the
frontend and backend plus a root npm manifest and Python pyproject file, but
those files are deleted in the working tree and must not be restored or
discarded automatically. The repository also has staged, unstaged, and
untracked documentation changes. All of these changes existed before Phase 0
implementation and were preserved.

## Toolchain confirmed

- Git branch: `main`
- Python: `3.13.7`
- Node.js: `22.23.1`
- npm: `10.9.8`
- Baseline Python requirement recorded in the deleted `pyproject.toml`:
  Python `>=3.11`
- Baseline frontend package: Next.js TypeScript app under `apps/web`
- Baseline backend package: FastAPI under `backend/api`
- Baseline package scripts: npm workspaces for frontend commands and Python
  pytest/Ruff/mypy commands

No active package manifest or lockfile is available to verify or execute these
baseline commands in the current working tree.

## Existing assets

Reusable project assets:

- `docs/PLAN.md`: product scope and delivery phases
- `docs/IMPLEMENTATION.md`: execution contract and phase acceptance gates
- `docs/WORKFLOW.md`: repository implementation conventions
- `docs/ARCHITECTURE.md`: target modular-monolith architecture
- `docs/plan.md`: an additional/lowercase project plan variant
- `README.md`: system overview and planned API surface
- `SECURITY.md`: security boundaries and testing expectations
- Git history: baseline skeleton and implementation documentation

## Gaps and risks

1. **No runnable application:** The working tree has no active frontend,
   backend entry point, dependency manifest, or test suite.
2. **Documentation duplication:** `docs/PLAN.md` and `docs/plan.md` overlap.
   Future work should treat `docs/PLAN.md` as the canonical product plan and
   reconcile the lowercase copy deliberately.
3. **Dirty repository:** Existing staged, unstaged, deleted, and untracked
   files may represent user work. They require reconciliation in later work,
   not destructive cleanup.
4. **Naming inconsistency:** Git baseline refers to `documint`, project docs
   refer to both WiseFlow and DocuMind, and one README baseline name differs
   from the repository. A stable product/repository name is not yet confirmed.
5. **Security model conflict:** The baseline plan describes an initial
   single-user application, while `SECURITY.md` and historical architecture
   files contain multi-tenant controls and a Supabase-oriented environment
   example. Phase 1 should not silently add tenancy or authentication;
   ownership of this decision is explicit but unresolved.
6. **No lockfiles:** Dependency reproducibility cannot yet be verified.
7. **Live-service configuration is absent:** PostgreSQL, Redis, Qdrant, object
   storage, and provider credentials are not active or verifiable.

## Confirmed development commands

Commands recorded in the baseline manifests:

```text
npm run dev:web
npm run build:web
npm run lint:web
npm run typecheck:web
npm run test:python
npm run lint:python
npm run format:python
npm run typecheck:python
```

These commands are not runnable until the manifests and source directories
that they reference are restored or intentionally recreated.

## Phase 1 concrete file-level plan

The first Phase 1 vertical slice should start with a minimal backend shell
and infrastructure configuration, then prove health and readiness:

1. Create `pyproject.toml` with FastAPI, Pydantic Settings, SQLAlchemy,
   Alembic, test, lint, and type-check dependencies.
2. Create `backend/api/app/main.py`, typed settings, API router, and health
   routes.
3. Create `backend/api/tests/` unit/API tests for settings and health behavior.
4. Create `backend/api/alembic.ini` and a minimal Alembic environment.
5. Add an initial database migration and disposable-database verification.
6. Add a PostgreSQL async/sync connection module appropriate to the selected
   driver and application lifetime.
7. Add Redis/Celery configuration only after the backend settings contract is
   stable.
8. Add isolated Qdrant and S3/R2 adapter modules with connectivity checks.
9. Add structured logging, request-ID middleware, safe exception mapping, and
   `/health` and `/ready` endpoints.
10. Create `docker-compose.yml` for local PostgreSQL and Redis, with optional
    Qdrant.
11. Create `.env.example` using placeholders and document all required
    variables.
12. Initialize `apps/web` and one strict TypeScript shell only after the backend
    entry point is testable.
13. Add root package/lock manifests and record setup commands in `README.md`.

Live external integrations should remain unverified until credentials and
services are available. Tests should use mocks or disposable local services.

## Phase 0 acceptance

- Existing work was inspected and was not overwritten or restored.
- Known gaps and risks are recorded.
- A concrete Phase 1 file-level plan is present.
- Repository-specific agent rules are recorded in `AGENTS.md`.
