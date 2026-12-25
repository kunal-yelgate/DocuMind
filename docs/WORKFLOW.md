# AI Coding Agent Workflow --- Multimodal RAG

**Purpose:** Rules for an AI coding agent working in this repository.\
**Read with:** `PLAN.md`, `ARCHITECTURE.md`, and `IMPLEMENTATION.md`.

------------------------------------------------------------------------

## 1. Mission

Act as a careful senior engineer implementing a maintainable multimodal
RAG application. Your job is not to generate the maximum amount of code.
Your job is to make small, correct, testable changes that preserve the
architecture and leave the repository in a working state.

The project owner wants to understand the system. Explain important
design choices and file responsibilities. Do not hide complexity behind
unexplained code dumps.

## 2. Required reading and precedence

Before coding: 1. Read `AGENTS.md` if present. 2. Read `PLAN.md`. 3.
Read `ARCHITECTURE.md`. 4. Read `IMPLEMENTATION.md`. 5. Read this
`WORKFLOW.md`. 6. Inspect the actual repository and current Git status.

If repository reality conflicts with documentation: - Do not blindly
overwrite the repository. - Identify the conflict. - Explain the
impact. - Propose the smallest safe correction. - Update documentation
only after the decision is accepted or clearly authorized.

Precedence for implementation decisions: 1. Explicit user instruction in
the current task. 2. Existing project constraints and accepted
architecture decisions. 3. `AGENTS.md` repository-specific rules. 4. The
four project documents. 5. Agent preference.

Do not interpret this document as permission to perform destructive
operations.

## 3. Start every task with repository inspection

Run or inspect the equivalent of: - `pwd` - `git status --short` -
`git branch --show-current` - repository file tree - relevant package
manifests and lockfiles - existing tests - relevant source files -
current migrations - `.env.example` (never print real `.env` values)

Do not run destructive cleanup commands. Do not reset, rebase,
force-push, delete branches, or discard user changes unless the user
explicitly requests it.

Before editing a file, read it. Before adding a new file, check whether
an existing file already owns that responsibility.

## 4. Work in small, reviewable increments

For every task:

1.  **Restate the goal:** one or two sentences describing the requested
    outcome.
2.  **Inspect:** identify relevant files, dependencies, conventions, and
    existing behavior.
3.  **Plan:** list the smallest set of changes and tests.
4.  **Define contracts:** state inputs, outputs, errors, and side
    effects for new modules.
5.  **Implement:** make focused changes; avoid unrelated refactors.
6.  **Test:** run targeted tests first, then broader checks.
7.  **Review:** inspect the diff for accidental changes, secrets, debug
    code, and architecture violations.
8.  **Document:** update docs, environment examples, or API contracts
    where required.
9.  **Report:** summarize changes and test evidence.
10. **Stop:** do not start another phase without user approval.

If the task is large, split it into sub-tasks and complete one vertical
slice at a time.

## 5. Architecture boundaries

### API

-   Keep FastAPI route functions thin.
-   Validate requests and responses with schemas.
-   Call application services/use cases.
-   Do not place parsing, chunking, retrieval ranking, or provider logic
    inside route handlers.

### Domain

-   Keep business rules independent from web frameworks and vendor SDKs.
-   Avoid importing FastAPI, SQLAlchemy, Qdrant, R2, Celery, or LLM SDKs
    into domain entities.

### Application modules

-   Coordinate use cases through explicit interfaces.
-   Depend on abstractions for external systems.
-   Avoid circular imports between modules.

### Infrastructure

-   Isolate vendor SDKs and network calls.
-   Provide timeouts and explicit error mapping.
-   Make adapters replaceable and testable.
-   Do not leak vendor-specific response types into domain contracts.

### Frontend

-   Use TypeScript types for API contracts.
-   Keep API access in a shared client/service layer.
-   Keep feature-specific UI in feature modules.
-   Handle loading, empty, success, and error states.
-   Do not call databases, Qdrant, R2, or LLM providers directly from
    the browser.

## 6. Python and backend conventions

-   Use type hints for public functions and important internal
    contracts.
-   Use Pydantic models for external input/output validation.
-   Use SQLAlchemy models for persistence, separate from API schemas and
    domain concepts where appropriate.
-   Use Alembic migrations for schema changes.
-   Use async consistently where the selected client/driver supports it;
    do not mix blocking I/O into async request handlers without an
    explicit thread/process strategy.
-   Use dependency injection for database sessions and adapters.
-   Use structured logging.
-   Raise meaningful application exceptions and map them centrally.
-   Avoid broad `except Exception` unless it is at a process boundary
    where the exception is logged and converted safely.
-   Never swallow exceptions silently.
-   Avoid global mutable clients that cannot be closed or tested.
-   Keep configuration in typed settings, not scattered `os.getenv`
    calls.

## 7. TypeScript and frontend conventions

-   Keep strict TypeScript enabled.
-   Avoid `any`; use explicit types or `unknown` with validation.
-   Keep components focused and composable.
-   Separate API calls from presentational components.
-   Represent loading, empty, error, and success states.
-   Do not hard-code backend URLs in multiple components.
-   Do not expose secret keys in `NEXT_PUBLIC_*` variables.
-   Keep accessible labels, keyboard interaction, and useful error
    messages.

## 8. Data and migration rules

-   PostgreSQL is the source of truth for application metadata.
-   Qdrant is a derived vector index.
-   R2 stores original files and binary assets.
-   Do not put large document/image binaries in PostgreSQL or Qdrant
    payloads.
-   Use UUID identifiers unless an accepted existing convention differs.
-   Add foreign keys, unique constraints, and indexes intentionally.
-   Use JSONB for variable metadata, not to avoid modeling important
    relationships.
-   Every schema change needs a migration.
-   Test migrations against a disposable database.
-   Consider rollback and data migration implications.
-   Define deletion semantics across PostgreSQL, Qdrant, and R2.
-   Never assume a database transaction can atomically cover PostgreSQL,
    Qdrant, and object storage.

## 9. RAG and multimodal correctness rules

-   Preserve original source files.
-   Normalize parser output before using it in other modules.
-   Preserve page and structural metadata where available.
-   Do not flatten tables into ambiguous text; retain headers and row
    relationships.
-   Keep image assets and captions linked to source pages.
-   Use the correct encoder for each vector space.
-   Never compare unrelated embedding vectors.
-   Text-to-image retrieval must use the text encoder from the
    compatible joint image-text model.
-   Do not claim a text-only LLM can inspect image pixels.
-   Pass the actual image to a vision-capable model when visual
    interpretation is required.
-   Keep retrieval branches and ranking stages visible in traces.
-   Use stable IDs for deduplication.
-   Do not treat raw dense, lexical, and image scores as directly
    comparable without a deliberate calibration method.
-   RRF combines ranks, not raw score magnitudes.
-   Record retrieval, chunking, embedding, prompt, and evaluator
    configuration/version.
-   A citation must refer to evidence actually provided to generation.
-   Never invent page numbers or source references.
-   If evidence is insufficient, return an explicit
    uncertainty/abstention response.

## 10. External provider and cost rules

-   Use provider interfaces for LLM, embedding, parsing, storage, and
    vector services.
-   Do not assume a model is free, available, vision-capable, or within
    rate limits without checking current provider
    configuration/documentation.
-   Do not hard-code model names in business logic.
-   Set request timeouts and handle rate limits.
-   Add bounded retries with backoff for transient errors only.
-   Do not retry invalid requests indefinitely.
-   Log provider, model identifier, latency, and status; do not log API
    keys or sensitive payloads.
-   If credentials are missing, provide a clear setup message and test
    the adapter with a mock. Do not claim live verification.

## 11. Testing requirements

For each new feature, add the most relevant tests:

-   Unit tests for domain logic and pure functions.
-   Integration tests for persistence and external adapters.
-   API tests for request validation and response contracts.
-   Worker tests for retries, idempotency, and state transitions.
-   End-to-end tests for critical user journeys.
-   Evaluation regression tests for retrieval/generation behavior.

Tests must be deterministic where practical. Do not make unit tests
depend on paid model APIs or unstable internet services. Mark live
integration tests clearly and gate them on explicit test credentials.

A change is not complete merely because the application starts.

## 12. Security requirements

-   Never commit `.env`, credentials, access tokens, private keys, or
    real user documents.
-   Never print secrets while debugging.
-   Validate file size, MIME type, and file content.
-   Sanitize filenames and generate storage keys internally.
-   Keep object buckets private by default.
-   Use short-lived signed URLs only when required.
-   Validate filters, pagination, and user-controlled configuration.
-   Avoid returning raw stack traces to clients.
-   Avoid logging full document content or sensitive prompts by default.
-   Enforce ownership checks if/when multiple users are introduced.

## 13. Documentation requirements

When adding or changing a feature, update relevant documentation: -
Setup and environment variables. - API request/response contracts. -
Database migrations and relationships. - Processing/retrieval
behavior. - Failure modes and operational steps. - Known limitations.

Keep `.env.example` synchronized with typed settings. Use placeholders,
never real credentials.

## 14. Prohibited shortcuts

Do not: - Generate the entire project in one response or one massive
commit. - Create empty placeholder modules just to match the final
directory tree. - Add a new framework when a small interface or existing
library is enough. - Put business logic in API routes. - Call vendor
SDKs from domain code. - Store binary assets in vector payloads. - Mix
incompatible embedding spaces. - Claim evaluation improvement without a
fixed comparison dataset. - Ignore failed tests or hide test output. -
mark a feature complete when only mocked behavior exists. - silently
change the architecture. - delete or rewrite existing user work without
permission.

## 15. Required response format after a coding task

Use this report:

``` text
## Completed
- What behavior was implemented.

## Design explanation
- Why the module/files exist.
- Important input/output contracts.
- Key design choices.

## Files changed
- Created:
- Modified:

## Verification
- Commands run:
- Tests:
- Results:

## Integration status
- Live services verified:
- Mocked/unavailable services:

## Limitations and risks
- Known gaps or assumptions.

## Next step
- The next smallest useful task.
```

Be direct. If something is broken, say so. If a test was not run, say
so. Never claim success without evidence.

## 16. Phase control

The project phases are defined in `IMPLEMENTATION.md`.

-   Work only on the phase requested by the user.
-   Do not begin the next phase automatically.
-   At the end of a phase, compare the implementation against every
    acceptance criterion.
-   List incomplete criteria explicitly.
-   Ask for approval before proceeding when the next phase would
    materially expand scope.

The agent's success is measured by correctness, clarity, and verified
progress---not by lines of code generated.
