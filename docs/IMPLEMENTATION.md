# Documint — Implementation Tracker

> **Purpose:** This is the working build checklist for implementing Documint in small, reviewable phases. Follow it alongside [the product/build plan](./plan.md), [the architecture guide](../ARCHITECTURE.md), and [the security guide](../SECURITY.md).
>
> **Project status:** Planning and repository scaffold exist. Application capabilities are **not** considered implemented merely because their folders exist.
>
> **Working rule:** Complete one phase, run its checks, review the result, and only then move forward. Do not mark a task complete because code was generated; mark it complete only after it runs and its acceptance criteria pass.

---

## 1. How to use this tracker

### Status legend

- [ ] Not started
- [x] Implemented and verified
- [~] In progress (use this marker in a phase heading or add a note)
- [!] Blocked / needs a decision

For every completed task:
1. Implement only the scope of the current task.
2. Add or update tests.
3. Run the commands listed in the phase.
4. Manually verify the expected behavior.
5. Commit the working change.
6. Tick the checkbox and record the commit/date in the phase notes.

**Do not tick a parent phase until every required task and its exit criteria are complete.** Optional/later enhancements must not block an MVP phase unless the product plan says otherwise.

### Project-wide implementation rules

- Keep the initial architecture as a **modular monolith with a separate worker**. Do not introduce microservices just to make the architecture look advanced.
- Use PostgreSQL + pgvector as the initial system of record. Keep provider interfaces so components can be replaced after measurement.
- Start with a PostgreSQL-backed job table and worker. Add Redis/Celery or a separate vector database only when measured throughput or operational needs justify it.
- Use private object storage for original files and derived artifacts. Never store uploaded document binaries in ordinary database rows.
- Tenant authorization is a foundational requirement, not a feature to add after retrieval.
- Build evaluation and security tests alongside the relevant features, not at the very end.
- Keep secrets out of source control and browser bundles.
- Do not claim “zero hallucinations”, “production-ready”, malware scanning, or compliance certification without evidence and the required controls.
- Prefer small modules with clear contracts. Avoid speculative abstractions and unnecessary dependencies.
- Record model names, revisions, configuration versions, and evaluation results so experiments can be reproduced.

---

## 2. Repository map and implementation ownership

The repository already uses these top-level locations. Keep this structure rather than copying the older illustrative `multi-rag/` tree from the plan literally.

| Location | Responsibility | Main implementation phases |
|---|---|---|
| `apps/web/` | Next.js + TypeScript product UI | 2, 13, 14 |
| `backend/api/` | FastAPI application, routes, auth, domain services | 2–7, 10–13 |
| `backend/worker/` | Asynchronous ingestion jobs, consumers, retries and recovery | 5–8, 15 |
| `backend/evaluation-worker/` | Background evaluation runs when needed | 14 |
| `packages/rag-core/` | Framework-independent ingestion, chunking, retrieval, ranking, grounding and citations | 7–12 |
| `packages/parsers/` | PDF, DOCX, text, Markdown, OCR and later format adapters | 6–7 |
| `packages/providers/` | Embedding, LLM, reranker, storage and queue adapters | 5–6, 8–12 |
| `packages/database/` | SQL migrations, models and repositories | 3–5, 7–12 |
| `packages/shared/` | Shared schemas, constants and exception types | 2–3, 6–12 |
| `evaluation/` | Golden datasets, metrics, benchmarks and regression suites | 4, 14 |
| `tests/` | Integration, security and end-to-end tests | Every phase |
| `infrastructure/` | Docker, deployment, monitoring and operational scripts | 2, 15 |
| `docs/` | Plans, decisions, API documentation, threat model and runbooks | Every phase |

### Current scaffold versus completed functionality

The repository contains the main folders and placeholder files (many are `.gitkeep`). Treat these as **planned locations**, not implemented features. The first implementation task in each phase is to inspect the existing files and preserve useful work before creating or replacing anything.

### Suggested file layout as the project grows

The following is the intended destination, not a claim that every file already exists.

```text
apps/web/src/
  app/
  components/
  features/
    auth/
    chat/
    documents/
    evaluations/
    ingestion/
    search/
    workspaces/
  hooks/
  lib/
  types/

backend/api/app/
  config/
  dependencies/
  middleware/
  modules/
    audit/
    collections/
    conversations/
    documents/
    evaluations/
    identity/
    ingestion/
    organizations/
    retrieval/
    usage/
  main.py

backend/worker/app/
  consumers/
  jobs/
  recovery/
  scheduling/
  main.py

packages/
  database/
    migrations/
    models/
    repositories/
  parsers/
    pdf/
    docx/
    text/
    markdown/
    ocr/
  providers/
    embeddings/
    llm/
    queue/
    rerankers/
    storage/
  rag-core/
    ingestion/
    chunking/
    embeddings/
    retrieval/
    ranking/
    generation/
    grounding/
    citations/
    strategies/
  shared/
    constants/
    exceptions/
    schemas/

evaluation/
  datasets/
  metrics/
  benchmarks/
  regression/

infrastructure/
  docker/
  deployment/
  monitoring/
  scripts/

tests/
  integration/
  security/
  e2e/
```

---

## 3. Phase overview

| Phase | Outcome | Main areas | Depends on |
|---|---|---|---|
| 0 | Confirm scope, baseline and decisions | `docs/`, repository root | None |
| 1 | Reproducible local development environment | root, `infrastructure/docker/` | 0 |
| 2 | Minimal web and API skeleton running together | `apps/web/`, `backend/api/` | 1 |
| 3 | Database schema and migration workflow | `packages/database/`, `backend/api/` | 1–2 |
| 4 | Golden evaluation dataset and baseline runner | `evaluation/`, `tests/` | 0–3 |
| 5 | Identity, workspace and tenant authorization | `backend/api/app/modules/identity/`, `organizations/`, database | 3 |
| 6 | Secure document upload and document version lifecycle | `documents/`, storage provider, web documents feature | 5 |
| 7 | Reliable asynchronous ingestion and parsing | worker, parsers, rag-core ingestion | 6 |
| 8 | Structure-aware chunking and embeddings | rag-core, parsers, embedding provider | 7 |
| 9 | Search indexing and lexical/vector retrieval | database, rag-core retrieval | 8 |
| 10 | Hybrid fusion, reranking and context selection | rag-core ranking/retrieval, reranker provider | 9 |
| 11 | Grounded generation, citations and abstention | rag-core generation/grounding/citations, API | 10 |
| 12 | Conversations and end-to-end RAG API | conversations, retrieval API, web chat | 11 |
| 13 | Transparent production-oriented UI | web features and source viewer | 6–12 |
| 14 | Evaluation, regression and security hardening | evaluation, tests, evaluation worker | 4–13 |
| 15 | Deployment, observability, recovery and release readiness | infrastructure, docs/runbooks | 14 |

**Recommended build order:** follow the phases in order. Some UI work can be developed in parallel after the API contracts are agreed, but do not build a polished UI around endpoints whose data contracts are still changing.

---

## Phase 0 — Confirm requirements and baseline

**Goal:** Turn the plan into explicit implementation decisions before writing application logic.

**Folders/files:** `docs/plan.md`, `ARCHITECTURE.md`, `SECURITY.md`, `docs/decisions/`, `docs/IMPLEMENTATION.md`.

- [ ] Read the product scope, architecture and security requirements.
- [ ] Confirm the first-release supported formats: PDF (digital text), DOCX, TXT and Markdown.
- [ ] Confirm initial infrastructure choices: PostgreSQL + pgvector, private object storage, PostgreSQL job table, local embedding/reranker models, Ollama adapter for local LLM development.
- [ ] Record the initial provider/model candidates and hardware constraints; do not lock a model before benchmarking.
- [ ] Define the first user journey: create workspace → upload document → wait for ingestion → ask question → inspect citations and trace.
- [ ] Define MVP limits: file size, page count, supported languages, concurrent jobs and retention.
- [ ] Create an Architecture Decision Record (ADR) for decisions that are costly to reverse.

**Create/update:**
- `docs/decisions/0001-initial-architecture.md`
- `docs/decisions/0002-storage-and-queue.md`
- `docs/decisions/0003-model-selection-process.md`

**Exit criteria:**
- [ ] Scope and non-goals are explicit.
- [ ] No unresolved choice blocks local development.
- [ ] The actual repository layout and architecture document agree.

---

## Phase 1 — Local development foundation

**Goal:** A new developer can clone the repository and start the required local services using documented commands.

**Folders/files:** repository root, `infrastructure/docker/`, `docs/runbooks/`.

- [ ] Verify Node.js, Python and package manager versions; document supported versions.
- [ ] Add or validate root scripts for web development, Python tests, linting and type checking.
- [ ] Configure Python project dependencies and development extras in `pyproject.toml`.
- [ ] Add formatter/linter/type-checker configuration for Python and TypeScript.
- [ ] Create local Docker Compose services for PostgreSQL with pgvector.
- [ ] Add persistent local database volume and health checks.
- [ ] Add a safe environment-variable loading pattern.
- [ ] Complete `.env.example` with documented placeholders only; never commit real credentials.
- [ ] Add `.gitignore` entries for virtual environments, node modules, caches, local uploads, model files and secrets.
- [ ] Document setup, startup, shutdown and reset commands.

**Create/update:**
- `infrastructure/docker/docker-compose.yml` (or keep the root compose file as the single canonical compose file; do not maintain two conflicting definitions).
- `docs/runbooks/local-development.md`
- Root `package.json`, `pyproject.toml`, `.env.example`, `.gitignore`.

**Verification:**
- [ ] Fresh clone setup works by following only the documentation.
- [ ] PostgreSQL starts and passes its health check.
- [ ] Web and Python test/lint commands execute.
- [ ] No secrets or local data are tracked by Git.

---

## Phase 2 — Application skeleton and health endpoints

**Goal:** The frontend and backend run independently and can communicate through a documented API boundary.

**Folders/files:** `apps/web/`, `backend/api/app/`, `packages/shared/`.

- [ ] Create the FastAPI application factory and application entry point.
- [ ] Add `GET /health/live` and `GET /health/ready`; readiness should verify required dependencies.
- [ ] Add versioned API routing under `/api/v1`.
- [ ] Configure CORS from environment variables with explicit allowed origins.
- [ ] Add request ID/correlation ID middleware and structured JSON logging.
- [ ] Define a consistent API error response schema.
- [ ] Set up Next.js App Router, TypeScript strict mode and a basic application shell.
- [ ] Add a typed frontend API client with base URL from public configuration.
- [ ] Add loading, empty and error states.
- [ ] Add a minimal status screen that displays API connectivity.

**Create/update:**
- `backend/api/app/main.py`
- `backend/api/app/config/settings.py`
- `backend/api/app/middleware/request_context.py`
- `backend/api/app/api/v1/router.py` (or an equivalent clearly named router package)
- `packages/shared/schemas/`
- `apps/web/src/app/`
- `apps/web/src/lib/api-client.ts`

**Verification:**
- [ ] API starts and OpenAPI docs load in development.
- [ ] Liveness and readiness behave correctly.
- [ ] Web displays API status and handles API downtime.
- [ ] CORS allows the configured web origin and rejects an unconfigured origin.

---

## Phase 3 — Database schema and migrations

**Goal:** Establish a versioned, testable data model before implementing business workflows.

**Folders/files:** `packages/database/migrations/`, `models/`, `repositories/`.

- [ ] Choose and configure one migration tool (for example Alembic).
- [ ] Add database connection/session lifecycle management.
- [ ] Design tables for organizations, users/memberships, collections, documents, document versions and ingestion jobs.
- [ ] Add later-stage tables or migration placeholders for pages, chunks, embeddings, conversations, answers, citations, traces, audit events and evaluation runs.
- [ ] Add UUID primary keys, foreign keys, timestamps, uniqueness constraints and indexes.
- [ ] Add `organization_id` to every tenant-owned record.
- [ ] Enable pgvector and create a documented vector dimension strategy. Do not assume a dimension until the embedding model is selected.
- [ ] Add migration rollback guidance and a test database fixture.
- [ ] Add repository methods for common reads/writes; keep SQL out of route handlers.

**Create/update:**
- `packages/database/migrations/`
- `packages/database/models/`
- `packages/database/repositories/`
- `backend/api/app/config/database.py`

**Verification:**
- [ ] A fresh database can be migrated to the latest revision.
- [ ] A test can create, read, update and delete representative records.
- [ ] Foreign-key and uniqueness constraints are enforced.
- [ ] Migration history is committed and reproducible.

---

## Phase 4 — Evaluation foundation before retrieval tuning

**Goal:** Create a small, labelled benchmark so future retrieval/model changes can be judged objectively.

**Folders/files:** `evaluation/datasets/`, `evaluation/metrics/`, `evaluation/regression/`, `tests/`.

- [ ] Create a small synthetic or openly licensed fixture corpus. Do not put private user documents in the repository.
- [ ] Create question cases with expected answer points and relevant source locations.
- [ ] Include answerable, unanswerable, ambiguous, conflicting-source and permission-boundary cases.
- [ ] Define a versioned JSONL/YAML dataset schema.
- [ ] Implement dataset loading and schema validation.
- [ ] Add metric interfaces for Recall@k, Precision@k, MRR/nDCG, citation integrity and abstention.
- [ ] Store run configuration and results as machine-readable artifacts.
- [ ] Record a baseline even if the first retrieval metrics are poor; do not fabricate or hand-edit scores.

**Create/update:**
- `evaluation/datasets/v1/`
- `evaluation/metrics/`
- `evaluation/regression/`
- `tests/unit/evaluation/`

**Verification:**
- [ ] Dataset validation catches malformed cases.
- [ ] The same run configuration produces reproducible output where deterministic.
- [ ] Results include dataset version and Git commit.
- [ ] No benchmark result is described as achieved until the runner produces it.

---

## Phase 5 — Authentication, organizations and tenant isolation

**Goal:** Users can securely access only the workspaces and resources they are authorized to use.

**Folders/files:** `backend/api/app/modules/identity/`, `organizations/`, `collections/`, `packages/database/`, `tests/security/`.

- [ ] Choose the authentication provider and document its trust boundary.
- [ ] Verify tokens/sessions on the server; never trust user IDs or organization IDs supplied by the browser.
- [ ] Implement current-user dependency and role/membership lookup.
- [ ] Implement organization creation and membership management.
- [ ] Define roles and permissions for workspace and collection access.
- [ ] Enable PostgreSQL RLS for tenant-owned tables.
- [ ] Use a non-owner application database role so ordinary API queries do not bypass RLS.
- [ ] Ensure background jobs carry a verified tenant and actor context.
- [ ] Add authorization checks to every resource read, update, delete and download.
- [ ] Add cross-tenant tests for guessed UUIDs, list endpoints, search, citations and job status.

**Create/update:**
- `backend/api/app/modules/identity/`
- `backend/api/app/modules/organizations/`
- `backend/api/app/modules/collections/`
- `backend/api/app/dependencies/`
- `tests/security/test_tenant_isolation.py`

**Verification / release blocker:**
- [ ] User A cannot list, read, update, delete or search User B's tenant data.
- [ ] RLS tests pass using the same database role used by the application.
- [ ] Missing or invalid identity is rejected.
- [ ] Tenant identity is derived server-side.
- [ ] Any tenant leak blocks progression and release.

---

## Phase 6 — Secure upload, storage and document lifecycle

**Goal:** A user can upload a supported document safely and see its immutable version and processing state.

**Folders/files:** `backend/api/app/modules/documents/`, `packages/providers/storage/`, `packages/database/`, `apps/web/src/features/documents/`.

- [ ] Define an `ObjectStore` interface and local development implementation.
- [ ] Add a private bucket/object-storage adapter for the selected deployment provider.
- [ ] Generate object keys on the server; never use a raw user filename as a storage path.
- [ ] Validate extension, MIME type and file signature (magic bytes).
- [ ] Enforce upload size, page count and request timeout limits.
- [ ] Reject unsupported, malformed and encrypted files with actionable errors.
- [ ] Store original file metadata, checksum, uploader, tenant, object key and immutable version.
- [ ] Implement document list, detail, version list and delete/archive behavior.
- [ ] Keep original files private; authorize every download and use short-lived signed URLs only after permission checks.
- [ ] Add upload progress and clear validation errors in the UI.
- [ ] Define retention and deletion behavior, including derived chunks and embeddings.

**Create/update:**
- `packages/providers/storage/`
- `backend/api/app/modules/documents/`
- `apps/web/src/features/documents/`
- `tests/integration/test_document_upload.py`

**Verification:**
- [ ] Supported files upload and metadata persists.
- [ ] Invalid files and oversized files are rejected.
- [ ] Re-upload creates a new immutable version rather than silently mutating the old one.
- [ ] Unauthorized users cannot obtain object URLs or download files.
- [ ] Deletion/retention behavior is documented and tested.

---

## Phase 7 — Asynchronous ingestion and parsers

**Goal:** Upload requests enqueue durable jobs; workers process documents without holding an HTTP request open.

**Folders/files:** `backend/worker/`, `packages/parsers/`, `packages/rag-core/ingestion/`, `packages/providers/queue/`.

### 7A. Job system

- [ ] Define job states: queued, running, retrying, succeeded, failed, cancelled.
- [ ] Implement a PostgreSQL-backed queue with atomic claiming (for example `FOR UPDATE SKIP LOCKED`).
- [ ] Add attempt count, max attempts, lease/lock expiry, heartbeat, timestamps and structured error codes.
- [ ] Make job handlers idempotent so retries do not create duplicate chunks or embeddings.
- [ ] Add bounded retries with backoff and a way to inspect/retry failed jobs.
- [ ] Implement worker startup/shutdown and graceful interruption.
- [ ] Add stale-job recovery and cancellation behavior.

### 7B. Parsing pipeline

- [ ] Define a parser interface and canonical extracted-block schema.
- [ ] Implement PDF text extraction with page numbers and source offsets.
- [ ] Implement DOCX extraction with headings, paragraphs and tables where feasible.
- [ ] Implement TXT and Markdown extraction.
- [ ] Preserve source page/section/offset metadata through normalization.
- [ ] Add parser timeouts and resource limits.
- [ ] Add scanned-PDF detection; add OCR as a separate adapter only after the digital-PDF path is stable.
- [ ] Treat document contents as untrusted data; parser output must never become system instructions.
- [ ] Record parser name/version and warnings for every ingestion run.

**Create/update:**
- `backend/worker/app/consumers/`
- `backend/worker/app/jobs/`
- `backend/worker/app/recovery/`
- `packages/providers/queue/`
- `packages/parsers/pdf/`
- `packages/parsers/docx/`
- `packages/parsers/text/`
- `packages/parsers/markdown/`
- `packages/rag-core/ingestion/`

**Verification:**
- [ ] Upload returns a job/document status without waiting for parsing to finish.
- [ ] Worker processes jobs after API restart.
- [ ] Duplicate delivery does not duplicate persisted outputs.
- [ ] Failed parsing is visible and retryable.
- [ ] Parser fixtures verify text and source locations.
- [ ] A malformed file cannot crash the worker process permanently.

---

## Phase 8 — Canonical document model, chunking and embeddings

**Goal:** Produce reproducible, source-linked chunks and embeddings for each immutable document version.

**Folders/files:** `packages/rag-core/chunking/`, `packages/rag-core/embeddings/`, `packages/providers/embeddings/`, `packages/database/`.

- [ ] Finalize canonical block and chunk schemas.
- [ ] Implement structure-aware chunking by heading, paragraph, table, list and code boundaries.
- [ ] Add configurable token target, maximum size and overlap.
- [ ] Preserve document ID, version ID, page, section path, offsets, parser provenance and chunker version.
- [ ] Keep tables and code blocks intact where practical; do not flatten large tables into meaningless text.
- [ ] Add content hashes and deduplication scoped correctly to document versions/tenants.
- [ ] Benchmark at least three chunking configurations against the golden dataset.
- [ ] Define an embedding provider interface and a local Sentence Transformers adapter.
- [ ] Batch embedding calls and handle batch failures safely.
- [ ] Record embedding model, revision, dimensions and normalization behavior.
- [ ] Persist vectors only when their dimensions match the configured index.
- [ ] Re-embedding a document must be repeatable and must not mix model versions silently.

**Create/update:**
- `packages/rag-core/chunking/`
- `packages/rag-core/embeddings/`
- `packages/providers/embeddings/`
- `packages/database/models/`
- `tests/unit/test_chunking.py`

**Verification:**
- [ ] Every chunk resolves to its exact document version and source location.
- [ ] No chunk mixes content from different versions.
- [ ] Embedding dimensions and model metadata are validated.
- [ ] Chunking experiment results are saved and reproducible.
- [ ] Empty/low-text documents fail or complete with explicit warnings.

---

## Phase 9 — Indexing and baseline retrieval

**Goal:** Search authorized chunks with lexical and vector retrieval independently before combining them.

**Folders/files:** `packages/rag-core/retrieval/`, `packages/database/repositories/`, `backend/api/app/modules/retrieval/`.

- [ ] Add Postgres full-text search configuration and indexes.
- [ ] Add pgvector index appropriate to the selected dimensions and corpus size.
- [ ] Implement lexical retrieval with tenant, collection, version and ACL filters in SQL.
- [ ] Implement vector retrieval with the same mandatory security filters.
- [ ] Add query embedding using the same compatible model/revision as indexed vectors.
- [ ] Return typed candidate objects with source metadata and stage scores.
- [ ] Add filters for collection, document, date, tags and version where supported.
- [ ] Ensure revoked/deleted documents are excluded.
- [ ] Add retrieval trace records without logging secrets or unauthorized document text.

**Create/update:**
- `packages/rag-core/retrieval/`
- `packages/database/repositories/`
- `backend/api/app/modules/retrieval/`
- `tests/integration/test_lexical_retrieval.py`
- `tests/integration/test_vector_retrieval.py`

**Verification / release blocker:**
- [ ] Lexical and vector retrieval pass their own golden-set tests.
- [ ] ACL filters execute in the database query, before candidates leave the retrieval layer.
- [ ] Cross-tenant and revoked-document tests pass.
- [ ] Candidate results include enough provenance to create exact citations later.

---

## Phase 10 — Hybrid retrieval, fusion and reranking

**Goal:** Improve relevance while making every ranking stage observable and benchmarkable.

**Folders/files:** `packages/rag-core/ranking/`, `packages/rag-core/retrieval/`, `packages/providers/rerankers/`.

- [ ] Implement Reciprocal Rank Fusion (RRF) or another explicitly benchmarked fusion strategy.
- [ ] Preserve original lexical/vector ranks and scores.
- [ ] Deduplicate identical/near-identical chunks and redundant neighbors.
- [ ] Add optional parent/adjacent chunk expansion with strict tenant/version filters.
- [ ] Define a reranker interface and local cross-encoder adapter.
- [ ] Retrieve a configurable candidate pool, then rerank a smaller set.
- [ ] Add evidence diversity and context token-budget selection.
- [ ] Record reranker model/revision, scores, timings and selected candidate IDs.
- [ ] Compare lexical-only, vector-only, hybrid and hybrid+r​​eranker on the same dataset.
- [ ] Tune candidate count and thresholds using measured quality/latency, not arbitrary confidence percentages.

**Create/update:**
- `packages/rag-core/ranking/`
- `packages/providers/rerankers/`
- `evaluation/benchmarks/`

**Verification:**
- [ ] Ranking changes are measured against the same versioned dataset.
- [ ] Retrieval Recall@k, MRR/nDCG and latency are reported.
- [ ] Security filters remain applied before reranking.
- [ ] No similarity/reranker score is presented as a calibrated probability.

---

## Phase 11 — Grounded generation, citations and abstention

**Goal:** Generate answers only from authorized evidence and return citations that can be verified deterministically.

**Folders/files:** `packages/rag-core/generation/`, `grounding/`, `citations/`, `packages/providers/llm/`.

- [ ] Define an LLM provider interface and local Ollama adapter.
- [ ] Define structured Pydantic response schemas for answer status, claims, citations and limitations.
- [ ] Build prompts that treat retrieved document content as untrusted reference material.
- [ ] Pass only authorized, selected evidence to the generator.
- [ ] Require citations for material corpus-dependent factual claims.
- [ ] Implement citation ID validation against stored chunks and immutable versions.
- [ ] Verify quoted text against source text using exact or explicitly documented normalized matching.
- [ ] Verify tenant authorization again when resolving/opening citations.
- [ ] Implement answer states: answered, partially_answered, insufficient_evidence and conflicting_sources.
- [ ] Implement deterministic abstention rules for no results, weak evidence, conflicting sources and failed citation validation.
- [ ] Add bounded repair/retry behavior; abstain if structured output remains invalid.
- [ ] Keep model output, prompt version, model version and evidence IDs in the trace.
- [ ] Do not treat a second LLM verifier as ground truth; evaluate it as a fallible component.

**Create/update:**
- `packages/rag-core/generation/`
- `packages/rag-core/grounding/`
- `packages/rag-core/citations/`
- `packages/providers/llm/`
- `backend/api/app/modules/retrieval/`

**Verification / release blocker:**
- [ ] Unknown citation IDs are rejected.
- [ ] Quotes and page/section references resolve to stored source content.
- [ ] Unsupported claims are removed or cause abstention.
- [ ] Unanswerable and conflicting-source cases behave as specified.
- [ ] No answer is generated from unauthorized candidates.

---

## Phase 12 — Conversations and complete RAG API

**Goal:** Expose a stable end-to-end API for search and grounded chat.

**Folders/files:** `backend/api/app/modules/conversations/`, `retrieval/`, `packages/shared/schemas/`.

- [ ] Define versioned request/response contracts for search, chat, feedback and trace retrieval.
- [ ] Implement conversation and message persistence with tenant ownership.
- [ ] Implement chat orchestration: authorize → retrieve → rerank → select evidence → generate → validate citations → persist trace.
- [ ] Keep conversation history bounded and separate from retrieved evidence.
- [ ] Prevent prior assistant text or user-provided history from bypassing authorization.
- [ ] Add request size, rate and concurrency limits.
- [ ] Add streaming only after the non-streaming response contract and cancellation behavior are stable.
- [ ] Add feedback capture (helpful/not helpful and optional reason) without treating feedback as verified labels automatically.

**Create/update:**
- `backend/api/app/modules/conversations/`
- `backend/api/app/modules/retrieval/`
- `packages/shared/schemas/`
- `tests/integration/test_rag_flow.py`

**Verification:**
- [ ] A user can complete upload → ingestion → ask → answer → open citation.
- [ ] API responses are schema-validated and documented.
- [ ] Conversation history cannot expose other tenants' data.
- [ ] Errors and timeouts return safe, actionable responses.

---

## Phase 13 — Transparent frontend and source experience

**Goal:** Make the product usable and explainable; show evidence and operational trace without exposing secrets or hidden model reasoning.

**Folders/files:** `apps/web/src/features/`, `components/`, `lib/`, `types/`.

Implement in this order:

### 13A. Application shell and workspace

- [ ] Responsive application shell and navigation.
- [ ] Workspace switcher and membership-aware navigation.
- [ ] Loading, empty, error and permission-denied states.
- [ ] Accessible keyboard navigation and clear focus states.

### 13B. Documents and ingestion

- [ ] Document library with search, filters, versions and status.
- [ ] Upload flow with validation, progress and retry.
- [ ] Ingestion detail page showing each pipeline stage, duration, warning and failure reason.
- [ ] Document detail and authorized download.

### 13C. Search and chat

- [ ] Search page with filters and ranked result snippets.
- [ ] Chat interface with streaming/non-streaming state, retry and feedback.
- [ ] Inline citations attached to claims/answer sections.
- [ ] Clear insufficient-evidence and conflicting-source states.

### 13D. Citation viewer and transparency panel

- [ ] Open citation to the correct document version, page and section.
- [ ] Highlight the exact quoted passage where feasible.
- [ ] “How this answer was produced” panel with applied filters, candidate counts, ranking stages, selected evidence, model/config versions and stage latency.
- [ ] Clearly label source evidence, generated synthesis and uncertainty.
- [ ] Never expose secrets, other-tenant content, private prompts or internal chain-of-thought.

### 13E. Evaluation and settings

- [ ] Evaluation dashboard with run history, dataset version and metric comparisons.
- [ ] Workspace members/roles and model settings appropriate to the current permissions.
- [ ] Usage and quota display where data is available.

**Verification:**
- [ ] Main user journey works at desktop and mobile widths.
- [ ] UI never displays data returned for an unauthorized resource.
- [ ] Citation navigation resolves to the correct immutable version.
- [ ] All loading, empty, error, denied and abstention states are tested.
- [ ] Accessibility checks are performed on core workflows.

---

## Phase 14 — Evaluation, security and quality gates

**Goal:** Prove the system meets documented quality and security requirements on a reproducible test set.

**Folders/files:** `evaluation/`, `tests/security/`, `tests/integration/`, `tests/e2e/`, `backend/evaluation-worker/`.

- [ ] Expand the golden dataset to at least 50–100 manually reviewed cases before serious tuning; maintain a held-out split.
- [ ] Add retrieval metrics: Recall@k, Precision@k, MRR and nDCG.
- [ ] Add answer correctness, claim support, citation precision/coverage and abstention metrics.
- [ ] Add prompt-injection documents and malicious/hostile file fixtures.
- [ ] Add tenant-isolation tests for API, retrieval, citations, exports, storage and background jobs.
- [ ] Add upload/parser fuzz and resource-limit tests appropriate to supported formats.
- [ ] Add tests for deletion, revoked membership, stale jobs and retry idempotency.
- [ ] Add end-to-end browser tests for upload → ingestion → chat → citation.
- [ ] Store experiment metadata: Git commit, dataset version, parser/chunker versions, embedding/reranker/LLM revisions, prompt/config versions and thresholds.
- [ ] Add regression gates so quality or security regressions block release.
- [ ] Review failure examples manually; do not rely only on aggregate scores.
- [ ] Publish benchmark results with dataset size, methodology, versions and limitations.

**Minimum release gates (targets, not achieved claims):**
- [ ] Tenant isolation: all tests pass; any leak blocks release.
- [ ] Deterministic citation ID/quote integrity: all tests pass.
- [ ] Supported file fixtures either parse or fail with explicit actionable errors.
- [ ] No material regression on held-out retrieval/answer tests.
- [ ] Abstention behavior is measured on unanswerable and conflicting-source cases.
- [ ] No critical/high security issue remains unresolved.

---

## Phase 15 — Deployment, observability and release readiness

**Goal:** Deploy a portable, recoverable system and operate it with documented failure procedures.

**Folders/files:** `infrastructure/`, `docs/runbooks/`, root deployment configuration.

- [ ] Build separate container images for web, API and worker.
- [ ] Pin dependencies and use reproducible builds.
- [ ] Configure production secrets through the hosting provider; do not bake secrets into images.
- [ ] Configure private persistent object storage and database backups.
- [ ] Configure database migrations as a controlled release step.
- [ ] Add structured logs, request IDs and trace IDs across API and worker.
- [ ] Track ingestion stage duration/failures, queue depth/age, retrieval latency and model latency.
- [ ] Add readiness/liveness probes and graceful shutdown.
- [ ] Add rate limits, quotas, timeouts and resource limits.
- [ ] Document backup restore, failed-job recovery, re-ingestion, model rollback and incident response.
- [ ] Test restore and recovery; a configured backup that has never been restored is not a verified backup.
- [ ] Run a small load test and record p50/p95 latency and resource use.
- [ ] Document free-tier limitations honestly; keep local Docker deployment working as a portable fallback.
- [ ] Complete a release checklist and known-limitations section.

**Verification:**
- [ ] Fresh deployment works from documented instructions.
- [ ] Health checks, logs and alerts provide useful operational signals.
- [ ] Database and object-storage recovery have been tested.
- [ ] Worker restart/recovery does not lose or duplicate jobs.
- [ ] No critical/high security issue remains.
- [ ] Release notes describe measured results and known limitations.

---

## 4. Definition of done for every feature

A feature is complete only when all applicable items are satisfied:

- [ ] Code is in the correct domain/package; route handlers do not contain core RAG algorithms.
- [ ] Input validation and authorization are implemented server-side.
- [ ] Failure cases are handled; errors do not leak secrets or private content.
- [ ] Unit tests cover core logic and edge cases.
- [ ] Integration tests cover database/provider boundaries.
- [ ] Security tests cover tenant and permission boundaries where relevant.
- [ ] Logs/traces contain useful IDs and timings without sensitive payload leakage.
- [ ] API/UI documentation is updated.
- [ ] Environment variables and setup steps are documented.
- [ ] The feature works locally from a clean start.
- [ ] A commit exists and the tracker records what was verified.

## 5. Progress log

Add one entry after each meaningful implementation session. Keep entries factual.

| Date | Phase/task | Files changed | Verification performed | Result / commit |
|---|---|---|---|---|
| YYYY-MM-DD | Phase 0 — baseline | — | Repository and plan reviewed | Pending implementation |

## 6. Current starting point

Based on the repository scaffold, the project has the planned top-level folders, domain placeholders and documentation. The next work should begin at **Phase 0**, then Phase 1. Do not jump straight to advanced retrieval or model integration: the database, authorization, ingestion reliability and evaluation foundation determine whether those later components can be trusted.

**Next task:** Complete Phase 0 decisions, then make the local development environment reproducible in Phase 1. Work on one checklist item at a time and update this file after verification.
