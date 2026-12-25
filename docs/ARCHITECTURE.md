# Multimodal RAG --- System Architecture

**Status:** Baseline architecture\
**Architecture style:** Modular monolith + background worker\
**Primary backend:** Python / FastAPI\
**Frontend:** Next.js / TypeScript

------------------------------------------------------------------------

## 1. Architecture overview

The application is one deployable backend codebase with clear internal
modules. The API process handles HTTP requests. A separate worker
process runs long-running ingestion and evaluation jobs using the same
application code and dependency configuration.

Do not split this into microservices at the start. Module boundaries and
interfaces are sufficient until there is measured operational need to
split a component.

``` mermaid
flowchart TB
    U[User] --> FE[Next.js Frontend]
    FE --> API[FastAPI API]
    API --> PG[(PostgreSQL)]
    API --> Q[(Qdrant)]
    API --> R2[(Cloudflare R2)]
    API --> REDIS[(Redis Queue)]
    REDIS --> W[Background Worker]
    W --> PARSER[Parser / Normalizer]
    W --> CHUNK[Chunking Registry]
    W --> EMB[Embedding Providers]
    W --> Q
    W --> PG
    W --> R2
    API --> RET[Retrieval Pipeline]
    RET --> Q
    RET --> PG
    RET --> LLM[LLM Provider Adapter]
    RET --> PG
    API --> EVAL[Evaluation Module]
    EVAL --> PG
```

## 2. Technology choices and responsibilities

  -----------------------------------------------------------------------
  Concern                 Initial choice          Responsibility
  ----------------------- ----------------------- -----------------------
  Web UI                  Next.js + TypeScript    Upload, document
                                                  explorer, chat, traces,
                                                  evaluation UI

  API                     FastAPI                 Validation, application
                                                  use cases, HTTP
                                                  contracts

  Relational data         PostgreSQL              Metadata, normalized
                                                  elements, chunks,
                                                  conversations, traces,
                                                  evaluations

  ORM/migrations          SQLAlchemy + Alembic    Persistence mapping and
                                                  schema evolution

  Vector search           Qdrant                  Dense vector
                                                  collections and vector
                                                  payload filters

  Object storage          Cloudflare R2           Original files and
                          (S3-compatible)         extracted binary assets

  Queue/cache             Redis                   Job broker and
                                                  short-lived
                                                  coordination/cache

  Worker                  Celery                  Ingestion and
                                                  evaluation jobs

  Parsing                 Unstructured + Poppler  Partition PDF/images and
                          + Tesseract + libmagic  detect/normalize document
                                                  formats

  Text embeddings         Sentence Transformers   Semantic text vectors
                          adapter                 

  Image/text joint        CLIP-compatible adapter Cross-modal image/text
  embeddings                                      retrieval

  LLM                     Provider abstraction;   Query rewriting and
                          Groq may be an initial  grounded answer
                          provider                generation where model
                                                  capability fits

  Evaluation              Ragas + custom Python   RAG quality and
                          metrics                 deterministic retrieval
                                                  evaluation

  Local development       Docker Compose          PostgreSQL and Redis;
                                                  optional local Qdrant
  -----------------------------------------------------------------------

Provider model names, dimensions, context limits, and quotas must be
configured and verified at implementation time. Do not hard-code
assumptions about free-tier availability.

## 3. High-level module boundaries

### 3.1 API layer

Responsibilities: - HTTP routing and request/response validation. -
Authentication boundary if added later. - Dependency injection. -
Calling application services/use cases. - Mapping domain errors to
stable HTTP errors.

Must not: - Contain business logic for chunking or retrieval. - Call
Qdrant SDK directly from route handlers. - Call cloud object storage
directly from route handlers. - Perform heavy parsing or embedding
synchronously in upload requests.

### 3.2 Domain layer

Contains core entities, value objects, enums, and business rules. It
should not import FastAPI, SQLAlchemy models, Qdrant SDK, or
provider-specific clients.

Core concepts: - Document - ProcessingRun - DocumentElement - Asset -
Chunk - ChunkingRun - Conversation - Message - RetrievalTrace -
EvaluationDataset - ExperimentRun

### 3.3 Application/modules layer

Coordinates use cases: - Ingestion - Chunking - Embedding and indexing -
Retrieval - Generation - Conversation management - Evaluation -
Observability

Modules depend on abstractions, not vendor SDKs.

### 3.4 Infrastructure layer

Implements interfaces for: - PostgreSQL repositories. - Qdrant vector
store. - R2 object storage. - Redis/Celery queue. - Parsing providers. -
Embedding providers. - LLM providers.

This is the only layer that should contain most vendor-specific SDK
imports.

## 4. Storage ownership

  -----------------------------------------------------------------------
  Data                    System of record        Notes
  ----------------------- ----------------------- -----------------------
  Document metadata and   PostgreSQL              Authoritative state
  status                                          

  Processing runs and     PostgreSQL              Stage-level status and
  errors                                          statistics

  Normalized elements     PostgreSQL              Content and structural
                                                  metadata

  Chunk records and       PostgreSQL              Canonical chunk
  relationships                                   metadata/content

  Original document bytes R2                      Do not store large
                                                  binaries in PostgreSQL

  Extracted image bytes   R2                      Referenced by asset
                                                  ID/storage key

  Dense vectors           Qdrant                  Vector index,
                                                  rebuildable from
                                                  canonical records

  Conversations and       PostgreSQL              Durable application
  messages                                        data

  Retrieval               PostgreSQL              Debugging and
  traces/results                                  reproducibility

  Evaluation datasets and PostgreSQL              Versioned experiment
  results                                         history
  -----------------------------------------------------------------------

PostgreSQL is the source of truth. Qdrant is a derived search index and
should be rebuildable. R2 stores binary objects. Do not treat vector
payloads as the canonical database.

## 5. Ingestion architecture

``` mermaid
flowchart TD
    A[Upload request] --> B[Validate MIME, size, checksum]
    B --> C[Store original in R2]
    C --> D[Create document + processing run]
    D --> E[Enqueue ingestion job]
    E --> F[Detect file type with libmagic and validate parser compatibility]
    F --> G[Partition document]
    G --> H[OCR scanned pages and extract PDF text/layout]
    H --> I[Normalize parser elements]
    I --> J[Extract assets and multimodal metadata]
    J --> K[Chunk by title and element type]
    K --> L[Summarize text and table chunks for retrieval]
    L --> M[Create LangChain Document records]
    M --> N[Generate text / joint image-text embeddings]
    N --> O[Index Qdrant + PostgreSQL lexical search]
    O --> P[Verify index consistency]
    P --> Q[Mark document indexed]
```

### Ingestion rules

-   Validate actual content type and size with `libmagic`, not filename
    extension or client MIME headers alone.
-   Compute checksum and define duplicate behavior.
-   Keep the original file.
-   Normalize parser output to an internal schema; do not let
    vendor-specific element classes leak across the application.
-   Use `poppler-utils` for PDF page/text or image conversion where the
    selected parser requires it.
-   Use Tesseract OCR for scanned pages and images with no usable native
    text. Record OCR status, language, and configuration.
-   Partition first, then route elements through type-specific chunking.
    The baseline text strategy is title-aware: keep content with its
    heading, and start a new chunk when the next heading is reached.
-   Represent each persisted chunk as a LangChain `Document` at the
    adapter boundary, with `page_content` and typed source metadata.
-   The stored `Document` is only a transport representation; canonical
    chunk and element records remain in PostgreSQL.
-   Summarize chunks when needed for embedding or retrieval context, but
    do not replace the original text with the summary. Store summary
    provenance and the summarization model/version.
-   Include nearby text, page, and caption metadata when creating
    table/image representations.
-   Qdrant remains the vector store. It may be run locally or through a
    hosted deployment; do not switch to a separate in-project vector
    store without an architecture decision.
-   Persist parser and pipeline versions.
-   Make each stage observable.
-   Use retry-safe operations and stable IDs where possible.
-   Mark partial failures explicitly; never mark a document indexed if
    required indexing steps failed.
-   On deletion, clean up Qdrant points and R2 objects as well as
    relational rows.

### Canonical document element

A normalized element should include fields similar to:

``` python
class DocumentElement:
    id: UUID
    document_id: UUID
    element_type: str
    content: str | None
    page_number: int | None
    sequence_number: int
    section_title: str | None
    bounding_box: dict | None
    asset_id: UUID | None
    metadata: dict
```

Keep the schema typed in the actual implementation. This example is
conceptual, not a demand to use a plain Python class without validation.

Element type examples: - `title` - `text` - `list_item` - `table` -
`image` - `caption` - `header` - `footer`

## 6. Chunking architecture

Implement a strategy interface and registry. Example conceptual
contract:

``` python
class ChunkingStrategy(Protocol):
    name: str
    version: str

    def chunk(self, elements, config) -> list[ChunkDraft]:
        ...
```

Strategies: - `by_title`: group content by document headings. -
`fixed_size`: predictable character/token windows with overlap. -
`recursive`: split by progressively smaller structural separators. -
`semantic`: split where semantic similarity changes; evaluate cost and
quality. - `parent_child`: create small retrieval chunks linked to
larger context chunks. - `table_aware`: preserve headers, row groups,
and table semantics. - `image_aware`: retain image asset, caption,
nearby text, and page metadata.

Not every strategy applies to every element. Table and image elements
need specialized handling. Persist strategy version and full
configuration in `chunking_runs`.

## 7. Multimodal embedding design

Use separate vector spaces and collections initially:

### `document_text`

-   Vector name: `text_dense`
-   Content: text chunks and structured text representations of tables.
-   Query encoder: the same text embedding model used to create the
    vectors.

### `document_images`

-   Vector name: `vision_joint`
-   Content: extracted images encoded by a CLIP-compatible image
    encoder.
-   Query encoder: text encoder from the compatible joint model family.

Important: - Sentence Transformer vectors and CLIP vectors are not
interchangeable. - Do not compare or fuse raw vector scores from
unrelated spaces as if they were calibrated. - Use rank fusion for
independently ranked branches when appropriate. - Store model, version,
dimensions, vector name, and content type with index metadata. -
Captions and visual descriptions help search and context, but do not
replace the source image. - If an answer requires visual interpretation,
pass the actual image to a vision-capable model. A text-only model
cannot inspect image pixels.

## 8. Retrieval architecture

``` mermaid
flowchart TD
    Q[User query + history] --> P[Normalize and classify]
    P --> RW[Optional history-aware rewrite]
    RW --> D[Dense text retrieval]
    RW --> S[PostgreSQL lexical retrieval]
    RW --> I[Optional image retrieval]
    D --> M[MMR / diversity selection]
    S --> F[RRF fusion]
    I --> F
    M --> F
    F --> R[Optional cross-encoder reranker]
    R --> C[Context assembly + token budget]
    C --> G[Grounded LLM generation]
    G --> A[Answer + citations]
    R --> T[Persist retrieval trace]
    C --> T
    G --> T
```

### Retrieval stage details

1.  Preserve the original query.
2.  Rewrite only when conversation history is needed to resolve a
    follow-up.
3.  Dense search in the matching embedding space.
4.  Lexical search through PostgreSQL full-text search initially.
5.  Optional image retrieval using the compatible joint text-image
    model.
6.  MMR for candidate diversity. Make lambda configurable and evaluate
    it; a starting value around 0.7 is only a hypothesis.
7.  RRF to combine ranked result lists. Use stable IDs and deduplicate.
8.  Optional cross-encoder reranking.
9.  Context assembly with token budget and typed evidence.
10. Grounded generation with source references.
11. Persist trace, candidate ranks/scores, selected context, and
    model/config versions.

RRF is rank-based. Do not assume scores from different retrieval
branches are directly comparable.

## 9. Context and citation contract

Each evidence item passed to generation should include: - Stable
evidence ID. - Document ID and filename/title. - Page number if
available. - Section title if available. - Content type. - Text or
structured table representation. - Asset reference where applicable. -
Retrieval branch and rank metadata for traceability.

The answer API should return structured citations, not just fabricated
inline page labels. The UI should resolve citation IDs to
document/page/asset views.

If page metadata is absent, say so. Do not invent page numbers. If
evidence is insufficient, the model should say that the uploaded sources
do not establish the answer.

## 10. Database model

Recommended logical entities:

  -----------------------------------------------------------------------
  Table                               Purpose
  ----------------------------------- -----------------------------------
  `documents`                         Uploaded file metadata, checksum,
                                      storage key, status

  `document_processing_runs`          Parser/pipeline execution, stages,
                                      errors, statistics

  `document_elements`                 Normalized text, tables, captions,
                                      layout metadata

  `assets`                            Extracted images and other binary
                                      assets

  `chunking_runs`                     Strategy, version, and
                                      configuration

  `chunks`                            Canonical chunks and optional
                                      parent relationship

  `chunk_elements`                    Many-to-many mapping between chunks
                                      and elements

  `vector_records`                    Link canonical chunk/asset records
                                      to Qdrant points

  `conversations`                     Conversation metadata

  `messages`                          User and assistant messages

  `retrieval_traces`                  Query and pipeline
                                      configuration/timings

  `retrieval_results`                 Candidate evidence, branch, ranks,
                                      scores

  `evaluation_datasets`               Dataset name and version

  `dataset_items`                     Questions, references, relevant
                                      evidence

  `experiments`                       Named experiment/configuration

  `experiment_runs`                   Execution against a dataset version

  `evaluation_results`                Metric values and per-item details
  -----------------------------------------------------------------------

### Database rules

-   Use UUID primary keys.
-   Add foreign keys and appropriate indexes.
-   Use JSONB for flexible parser metadata/configuration, not as a
    replacement for columns that need relational constraints or queries.
-   Use migrations for all schema changes.
-   Keep ownership boundary fields such as `owner_id` where useful, even
    in a single-user first release, but do not build a full tenancy
    system.
-   Enforce that a vector record points to exactly one canonical chunk
    or asset.
-   Define deletion and cascade behavior deliberately.
-   Store model and pipeline versions to support reproducibility.

## 11. API surface

Base prefix: `/api/v1`

### Documents

-   `POST /documents`
-   `GET /documents`
-   `GET /documents/{document_id}`
-   `DELETE /documents/{document_id}`
-   `GET /documents/{document_id}/status`
-   `POST /documents/{document_id}/reprocess`

### Ingestion inspection

-   `GET /documents/{document_id}/elements`
-   `GET /documents/{document_id}/chunks`
-   `GET /documents/{document_id}/assets`
-   `GET /documents/{document_id}/processing-runs`
-   `GET /processing-runs/{run_id}`
-   `GET /chunks/{chunk_id}`
-   `POST /documents/{document_id}/chunking-runs`

### Chat and retrieval

-   `POST /conversations`
-   `GET /conversations`
-   `GET /conversations/{conversation_id}`
-   `DELETE /conversations/{conversation_id}`
-   `POST /conversations/{conversation_id}/messages`
-   `POST /retrieval/search`
-   `GET /traces/{trace_id}`
-   `GET /traces/{trace_id}/results`

Use Server-Sent Events for answer streaming if the chosen deployment
supports reliable streaming. Persist the final message and trace even if
streaming disconnects.

### Evaluation

-   `POST /evaluations/datasets`
-   `GET /evaluations/datasets`
-   `POST /evaluations/experiments`
-   `GET /evaluations/experiments`
-   `POST /evaluations/experiments/{experiment_id}/run`
-   `GET /evaluations/runs/{run_id}`
-   `GET /evaluations/runs/{run_id}/results`
-   `GET /evaluations/compare`

### System

-   `GET /health` --- process liveness only.
-   `GET /ready` --- readiness/dependency checks.
-   `GET /api/v1/system/capabilities`
-   `GET /api/v1/system/providers`

Validate limits on all user-controlled retrieval settings. Do not expose
provider secrets or internal exception traces.

## 12. Suggested repository layout

``` text
multimodal-rag/
├── frontend/
│   └── src/
│       ├── app/
│       ├── components/
│       ├── features/
│       ├── hooks/
│       ├── lib/
│       ├── stores/
│       └── types/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   ├── core/
│   │   ├── domain/
│   │   ├── modules/
│   │   │   ├── ingestion/
│   │   │   ├── retrieval/
│   │   │   ├── generation/
│   │   │   ├── conversation/
│   │   │   ├── evaluation/
│   │   │   └── observability/
│   │   ├── infrastructure/
│   │   │   ├── database/
│   │   │   ├── vector_store/
│   │   │   ├── object_storage/
│   │   │   ├── embeddings/
│   │   │   ├── llm/
│   │   │   └── queue/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── workers/
│   ├── alembic/
│   └── tests/
├── evaluation/
│   ├── datasets/
│   ├── configurations/
│   ├── baselines/
│   ├── experiments/
│   └── reports/
├── infrastructure/
│   ├── docker/
│   └── scripts/
├── docs/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── AGENTS.md
└── README.md
```

This is the target structure, not a requirement to create every
directory in Phase 1. Create directories when their first real
implementation is needed.

## 13. Configuration and secrets

Use typed settings loaded from environment variables. Provide
`.env.example` with placeholders only. Never commit `.env`, API keys,
credentials, or real user documents.

Expected settings include: - `APP_ENV`, `DEBUG`, `APP_NAME` -
`DATABASE_URL` - `REDIS_URL` - `QDRANT_URL`, `QDRANT_API_KEY` -
`R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`,
`R2_BUCKET_NAME` - LLM provider and API key - text and vision embedding
model identifiers - upload limits and allowed MIME types

Use separate development and production credentials. Avoid logging
secrets, signed URLs, or full sensitive document content.

## 14. Reliability and failure handling

-   Queue jobs must have explicit states, retry policy, and failure
    reason.
-   Use idempotency keys or deterministic external IDs where
    appropriate.
-   Avoid a database transaction that remains open during slow external
    API calls.
-   Use an outbox or reconciliation approach if cross-system consistency
    becomes necessary.
-   Treat Qdrant as rebuildable from PostgreSQL records and stored
    source assets.
-   A failed partial index must not be reported as a successful
    document.
-   Define cleanup for orphaned R2 assets and Qdrant points.
-   Add timeouts to external calls.

## 15. Security and privacy baseline

-   Validate upload type, size, and content.
-   Sanitize filenames; never use a user filename as a raw storage path.
-   Keep object storage private by default.
-   Use short-lived signed URLs when browser access is needed.
-   Restrict CORS to known frontend origins outside local development.
-   Validate all query filters and pagination limits.
-   Keep secrets in environment/secret management.
-   Do not log document text, access tokens, or signed URLs by default.
-   If multi-user access is introduced, enforce ownership checks at
    every document, conversation, and asset boundary.

## 16. Architecture decision rules

Before adding a new library or service, answer: 1. What responsibility
does it own? 2. Which existing module would otherwise own that
responsibility? 3. What interface isolates it? 4. What operational cost
and failure mode does it add? 5. How will it be tested? 6. Can the
project deliver the same value with a simpler component?

Do not add microservices, Kubernetes, Kafka, a graph database, or
multiple overlapping orchestration frameworks without a demonstrated
requirement.
