# Multimodal RAG --- Phase-wise Implementation Guide

**Purpose:** This is the execution contract for developers and AI coding
agents.\
**Rule:** Implement one phase at a time. Do not skip acceptance gates.

------------------------------------------------------------------------

## 1. Implementation rules

1.  Inspect the existing repository before creating, moving, or
    replacing files.
2.  Preserve existing Git history and working code.
3.  Read `PLAN.md`, `ARCHITECTURE.md`, `WORKFLOW.md`, and `AGENTS.md`
    before implementation.
4.  Do not create all target directories and placeholder files on day
    one.
5.  For each task, define responsibility, inputs, outputs, failure
    behavior, and tests.
6.  Use interfaces at external-service boundaries.
7.  Keep route handlers thin.
8.  Use migrations for database schema changes.
9.  Never hard-code secrets or provider-specific assumptions.
10. Run tests and relevant lint/type checks before declaring completion.
11. If a required service credential is unavailable, implement and test
    a clear adapter boundary with a mock/local test; do not pretend the
    live integration was verified.
12. Stop at the phase gate and report results before moving on.

## 2. Phase 0 --- Repository discovery and technical baseline

### Objective

Understand what already exists and agree on the actual starting point.

### Tasks

-   Inspect repository tree, README, package manifests, backend entry
    points, migrations, environment files, tests, and Git status.
-   Identify existing code that can be reused.
-   Identify incompatible or duplicated patterns.
-   Confirm Python and Node versions.
-   Confirm package manager and lockfiles.
-   Confirm whether the repository is empty, partially implemented, or
    already functional.
-   Create or update architecture decision records for material
    deviations.

### Deliverables

-   Repository assessment.
-   Confirmed development commands.
-   Initial `AGENTS.md`.
-   Updated documentation if the existing repository differs from the
    baseline.

### Acceptance gate

-   No existing work was overwritten without justification.
-   Known gaps and risks are listed.
-   The next phase has a concrete file-level plan.

## 3. Phase 1 --- Foundation

### Objective

Create a runnable frontend/backend foundation and verify core
infrastructure connectivity.

### Scope

-   Next.js + TypeScript frontend shell.
-   FastAPI backend.
-   Pydantic Settings configuration.
-   PostgreSQL connection using SQLAlchemy.
-   Alembic migration setup.
-   Redis connection and local service.
-   Qdrant client adapter and connectivity check.
-   R2/S3-compatible object storage adapter and connectivity check.
-   Structured logging and request IDs.
-   Docker Compose for local PostgreSQL and Redis.
-   Health and readiness endpoints.
-   Basic automated tests and setup docs.

### Suggested initial backend layout

``` text
backend/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── router.py
│   │   └── routes/
│   │       └── health.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── exceptions.py
│   └── infrastructure/
│       ├── database/
│       │   ├── connection.py
│       │   └── base.py
│       ├── vector_store/
│       │   └── qdrant_client.py
│       └── object_storage/
│           └── r2_client.py
├── alembic/
├── tests/
├── pyproject.toml
└── .env.example
```

### Implementation order

1.  Initialize or inspect Git repository.
2.  Initialize frontend.
3.  Initialize backend and app entry point.
4.  Add typed settings and `.env.example`.
5.  Add PostgreSQL engine/session lifecycle.
6.  Configure Alembic and prove one migration works.
7.  Add Redis service and connectivity check.
8.  Add Qdrant adapter and health check.
9.  Add R2 adapter and test upload/download/delete using a test object.
10. Add structured logging, request ID middleware, and safe error
    handling.
11. Add `/health` and `/ready`.
12. Add tests.
13. Write setup documentation.

### Acceptance criteria

-   Frontend starts using documented commands.
-   Backend starts using documented commands.
-   PostgreSQL connection succeeds.
-   Alembic upgrade and downgrade behavior is verified in a disposable
    development database.
-   Redis connectivity succeeds.
-   Qdrant connectivity is verified when credentials are available.
-   R2 test object can be uploaded, read, and deleted when credentials
    are available.
-   `/health` reports process liveness.
-   `/ready` reports dependency readiness without leaking secrets.
-   Tests pass.
-   `.env` and credentials are not committed.

### Do not build in Phase 1

-   Document parsing.
-   Chunking.
-   Embeddings.
-   Retrieval.
-   Chat generation.
-   Evaluation UI.
-   Complex authentication.

## 4. Phase 2 --- Document ingestion foundation

### Objective

Upload documents and convert them into inspectable, normalized elements.

### Tasks

1.  Define supported formats and size limits.
2.  Implement upload API with MIME/content validation.
3.  Compute SHA-256 checksum and define duplicate behavior.
4.  Store original file in R2.
5.  Create document and processing-run database models/migrations.
6.  Add queue abstraction and Celery worker.
7.  Implement parser adapters around Unstructured, with `libmagic` for
    content detection and Poppler/Tesseract for PDF/OCR prerequisites.
8.  Normalize parser output into canonical `DocumentElement` records.
9.  Preserve page, sequence, title, metadata, and layout information
    where available.
10. Implement processing status and error reporting.
11. Add document list/detail/status APIs.
12. Add a minimal upload and document-status UI.

### Acceptance criteria

-   Upload creates a durable document record and original object.
-   Unsupported and oversized files are rejected with clear errors.
-   A valid test document is parsed in a background job.
-   Normalized elements are persisted and retrievable.
-   Job state and failure reason are visible.
-   Retry behavior does not create uncontrolled duplicate elements.
-   Tests cover validation, normalization, persistence, and worker
    behavior.

### Important design constraints

Do not let Unstructured-specific object types become the application's
domain model. Convert them at the parser boundary.

The ingestion baseline should implement this sequence:

1. Validate the file signature, MIME type, size, and parser support.
2. Detect PDF/image/text formats using `libmagic` and normalize the
   format-specific extraction path.
3. Partition PDF and office documents with Unstructured.
4. Use Poppler for PDF conversion/rendering and Tesseract OCR for
   scanned or image-only pages.
5. Normalize titles, text, lists, tables, captions, images, headers,
   footers, pages, and layout metadata.
6. Chunk text by heading/title, starting a new chunk at each title
   boundary. Route tables and images to specialized strategies.
7. Create table/image retrieval representations from canonical source
   content and preserve original source references.
8. Optionally summarize chunks for retrieval, while retaining the full
   canonical text and summary metadata.
9. Adapt each chunk to a LangChain `Document` with stable chunk ID,
   document ID, page, section, content type, asset reference, and parser
   configuration in metadata.
10. Generate embeddings and index through the existing vector-store
    adapter. The initial implementation remains Qdrant.

## 5. Phase 3 --- Multimodal processing, chunking, and indexing

### Objective

Convert normalized elements into searchable text and image evidence.

### Tasks

1.  Add `assets`, `chunking_runs`, `chunks`, `chunk_elements`, and
    `vector_records` models/migrations.
2.  Extract embedded images and persist them in R2.
3.  Preserve image page number, dimensions, bounding box, and nearby
    caption/context where available.
4.  Define `ChunkingStrategy` interface and registry.
5.  Implement a baseline title-aware or recursive text chunker.
6.  Implement table-aware representation that preserves headers and row
    grouping.
7.  Implement image-aware records that preserve asset reference and
    caption/context.
8.  Add text embedding provider interface and one selected model
    adapter.
9.  Add CLIP-compatible image and text encoder adapter for joint
    image-text retrieval.
10. Create Qdrant collections with explicit vector names and dimensions.
11. Add PostgreSQL full-text indexing for lexical retrieval.
12. Persist model and strategy versions/configurations.
13. Add chunk and asset inspection endpoints/UI.
14. Add re-index and consistency checks.

### Acceptance criteria

-   Text chunks map back to source elements.
-   Table chunks preserve meaningful row/header context.
-   Image assets remain accessible in object storage.
-   Text vectors and joint image-text vectors are stored in separate,
    correctly configured spaces.
-   Text queries use the matching text encoder for each retrieval
    branch.
-   Qdrant points can be traced to canonical database records.
-   A failed indexing run is not marked successful.
-   Integration tests verify indexing and retrieval smoke tests.

### Do not do

-   Compare unrelated vector spaces.
-   Store large image binaries in Qdrant payloads.
-   Treat captions as equivalent to original image pixels.
-   Apply every chunking strategy to every element.

## 6. Phase 4 --- Retrieval engine

### Objective

Retrieve relevant evidence from text, tables, and images with
inspectable ranking behavior.

### Tasks

1.  Define retrieval request and result contracts.
2.  Implement query normalization and filters.
3.  Implement history-aware query rewriting behind an optional
    interface.
4.  Implement dense text retrieval.
5.  Implement PostgreSQL lexical retrieval.
6.  Implement image retrieval using the compatible joint embedding
    space.
7.  Implement MMR as a configurable post-retrieval selection stage.
8.  Implement RRF over ranked branches.
9.  Implement stable deduplication and source-aware result typing.
10. Add optional cross-encoder reranking behind an interface.
11. Persist retrieval traces and candidate result details.
12. Build a retrieval inspection API and basic UI.

### Acceptance criteria

-   Each branch can be tested independently.
-   Results identify source document, page, chunk/asset, branch, rank,
    and relevant score.
-   RRF does not depend on raw scores being calibrated across branches.
-   MMR configuration is recorded.
-   Duplicate evidence is handled consistently.
-   Trace records reproduce the effective configuration.
-   Tests include exact-term, semantic, table, image, and no-result
    cases.

### Evaluation gate

Create a small manually reviewed query set before tuning `top_k`, MMR
lambda, fusion, or reranking. Do not tune against a handful of
cherry-picked examples.

## 7. Phase 5 --- Grounded chat and citations

### Objective

Turn retrieved evidence into useful answers with traceable citations.

### Tasks

1.  Add conversations and messages models/migrations.
2.  Implement conversation history retrieval and bounded history
    selection.
3.  Implement context assembly with token budget.
4.  Preserve typed evidence: text, table, image, metadata, source
    references.
5.  Implement LLM provider interface and configured provider adapter.
6.  Add prompt templates with explicit evidence-grounding instructions.
7.  Add structured answer and citation schema.
8.  Validate that returned citations refer to evidence supplied to the
    model.
9.  Add abstention behavior when evidence is insufficient.
10. Add SSE streaming if supported by the runtime.
11. Add chat UI with citations and source navigation.
12. Persist message, trace, and model/config versions.

### Acceptance criteria

-   User can ask questions about indexed documents.
-   Answer citations resolve to actual retrieved evidence.
-   Unsupported claims are not presented as sourced facts.
-   Follow-up questions use history only when needed.
-   Image questions requiring visual interpretation send the actual
    image to a vision-capable model.
-   Streaming disconnects do not corrupt persisted conversation state.
-   Tests cover grounded, partially supported, unsupported, and
    multimodal questions.

## 8. Phase 6 --- Evaluation harness

### Objective

Measure retrieval and answer quality and compare configurations
reproducibly.

### Tasks

1.  Define versioned dataset and dataset-item schemas.
2.  Add import/export format for evaluation questions and evidence
    references.
3.  Create a manually reviewed baseline dataset.
4.  Implement deterministic retrieval metrics: Recall@K, Precision@K,
    MRR, nDCG@K, hit rate.
5.  Integrate selected Ragas metrics where appropriate.
6.  Add custom citation validity and coverage checks.
7.  Define experiment configuration snapshots.
8.  Implement asynchronous experiment runs.
9.  Persist per-item and aggregate metrics.
10. Build comparison reports and UI.
11. Record evaluator version, model/provider, prompts, and run settings.
12. Document metric limitations and interpretation.

### Acceptance criteria

-   Same dataset and configuration can be rerun.
-   Runs store immutable configuration snapshots.
-   Per-question failures can be inspected.
-   Retrieval metrics are separate from generation metrics.
-   Comparison uses matching dataset versions.
-   Reports show sample count and failures, not just a single score.
-   A baseline and at least one changed configuration can be compared.

### Evaluation discipline

A metric is a signal, not ground truth. Manually inspect representative
successes and failures. Do not claim improvement from a tiny or biased
dataset.

## 9. Phase 7 --- Hardening and deployment

### Objective

Prepare the system for reliable demonstration and controlled real-world
use.

### Tasks

-   Add authentication/authorization if deployment requires multiple
    users.
-   Enforce ownership checks at every data boundary.
-   Review upload security, MIME validation, and object access.
-   Add rate limits and request size limits.
-   Add worker retry/backoff and dead-letter/failure inspection
    strategy.
-   Add structured metrics, tracing, and alertable health checks.
-   Add database backup and recovery instructions.
-   Add Qdrant re-index/rebuild procedure.
-   Add orphaned asset/vector reconciliation.
-   Add load and latency tests for realistic document sizes.
-   Review privacy, retention, and deletion behavior.
-   Deploy frontend, API, worker, PostgreSQL, Redis, Qdrant, and R2
    configuration.
-   Document environment setup, operations, limitations, and cost
    assumptions.

### Acceptance criteria

-   Deployment can be reproduced from documentation.
-   Secrets are managed outside source control.
-   Critical failure modes are tested or documented.
-   Backups and recovery steps are documented.
-   Logs and health checks are useful.
-   No known critical security issue remains open.

## 10. Cross-phase testing strategy

  -----------------------------------------------------------------------
  Test type                           What it protects
  ----------------------------------- -----------------------------------
  Unit                                Domain rules, normalization,
                                      chunking, ranking, metrics

  Integration                         PostgreSQL, Redis, Qdrant, R2,
                                      parser/provider adapters

  API                                 Validation, status codes, response
                                      contracts, pagination

  Worker                              Retries, idempotency, state
                                      transitions, failure handling

  End-to-end                          Upload → index → retrieve → answer
                                      → citation

  Evaluation regression               Quality changes across fixed
                                      datasets

  Security                            Upload validation, access checks,
                                      secret/log leakage
  -----------------------------------------------------------------------

Use mocks for deterministic unit tests. Use disposable services or
isolated test resources for integration tests. A mock test does not
prove a live cloud integration works.

## 11. Required phase completion report

At the end of each phase, the AI agent must report:

``` text
Phase:
Goal:
Repository state before changes:
Files created:
Files modified:
Design decisions:
Commands executed:
Tests executed:
Test results:
Live integrations verified:
Integrations mocked or not configured:
Known limitations:
Risks:
Acceptance criteria status:
Recommended next phase:
```

Do not proceed to the next phase until the user approves or explicitly
asks to continue.
