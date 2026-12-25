# WiseFlow

WiseFlow is a multimodal Retrieval-Augmented Generation (RAG) platform that turns documents into searchable, traceable knowledge. It is designed to ingest text and visual documents, preserve document structure and source context, retrieve relevant evidence, and generate answers that cite the information used.

Unlike a basic chatbot connected to a vector database, WiseFlow treats ingestion, chunking, retrieval, answer grounding, and evaluation as inspectable parts of the system.

## Why WiseFlow

Most RAG implementations lose important document context. Headings, tables, page boundaries, images, and source relationships are often flattened into plain text. This makes retrieval inaccurate and generated answers difficult to verify.

WiseFlow addresses these problems with:

- Structure-aware document parsing
- Separate handling for text, tables, and images
- Separate text and joint image-text embedding spaces
- Dense and lexical retrieval
- Ranked-result fusion and optional reranking
- Evidence-based answer generation with citations
- Processing, retrieval, and evaluation traces
- Repeatable RAG evaluation experiments

## Project status

WiseFlow is at the foundation stage. The repository has a minimal Next.js web
app and a FastAPI backend with health/readiness checks and local-service
configuration. The document upload, processing, search, chat, and evaluation
workflows are still planned; the architecture documents describe the target,
not features that are already complete.

The delivery plan is divided into phases:

1. Repository and infrastructure foundation
2. Document ingestion and normalized elements
3. Multimodal chunking and indexing
4. Dense, lexical, and image retrieval
5. Grounded chat and citations
6. Evaluation datasets and experiment runs
7. Security, observability, deployment, and recovery hardening

See [PLAN.md](docs/PLAN.md), [ARCHITECTURE.md](docs/ARCHITECTURE.md), [IMPLEMENTATION.md](docs/IMPLEMENTATION.md), and [WORKFLOW.md](docs/WORKFLOW.md) for the implementation contract.

## Core features

### Document ingestion

- Upload text, PDF, office, and supported image documents
- Detect file signatures with `libmagic`
- Partition documents with Unstructured
- Use Poppler for PDF conversion and Tesseract OCR for scanned content
- Preserve titles, page numbers, sequence, layout, bounding boxes, and captions
- Normalize parser output into canonical document elements
- Keep original documents and extracted assets in object storage

### Content-aware chunking

- Title-aware text chunking
- Fixed-size and recursive chunking strategies
- Table-aware chunks that retain headers and row relationships
- Image-aware records that preserve asset references and nearby context
- Parent-child chunk relationships where needed
- Configurable strategy registry instead of one chunking rule for every format

### Multimodal indexing

- Text embeddings for text and structured table representations
- CLIP-compatible image and text embeddings for joint image-text retrieval
- Separate vector collections and clearly recorded model dimensions
- Qdrant for vector search
- PostgreSQL full-text search for lexical retrieval
- LangChain `Document` objects as an adapter-level transport format
- Stable links from chunks and assets back to canonical database records

### Retrieval and generation

- Query normalization and optional conversational query rewriting
- Dense text retrieval
- PostgreSQL lexical retrieval
- Optional image retrieval
- Configurable MMR candidate selection
- Reciprocal Rank Fusion for rank-based branch combination
- Optional cross-encoder reranking
- Bounded context assembly
- Structured, source-grounded answers
- Citation validation so every citation refers to evidence sent to the model
- Abstention when uploaded evidence is insufficient

### Evaluation and observability

- Versioned evaluation datasets
- Repeatable experiment configurations
- Deterministic retrieval metrics
- Answer, citation, and context quality metrics
- Retrieval trace and candidate inspection
- Processing-run stage status and timing
- Provider, parser, chunker, embedding, and prompt version tracking

## Architecture overview

WiseFlow uses a modular monolith with a separate background worker. The API remains thin, domain rules stay independent of providers, and external systems are isolated behind adapters.

```mermaid
flowchart TD
    U[User] --> FE[Next.js frontend]
    FE --> API[FastAPI API]
    API --> PG[(PostgreSQL)]
    API --> REDIS[(Redis / job queue)]
    API --> R2[(Cloudflare R2)]
    API --> Q[(Qdrant)]

    REDIS --> WORKER[Background worker]
    WORKER --> DETECT[libmagic detection]
    DETECT --> PARSE[Unstructured / Poppler / Tesseract]
    PARSE --> NORMALIZE[Canonical document elements]
    NORMALIZE --> CHUNK[Chunking registry]
    CHUNK --> EMB[Text / joint image-text embeddings]
    EMB --> PG
    EMB --> Q
    EMB --> R2

    API --> RET[Retrieval pipeline]
    RET --> PG
    RET --> Q
    RET --> RRF[MMR / RRF / reranking]
    RRF --> LLM[LLM provider]
    LLM --> ANSWER[Grounded answer + citations]
    ANSWER --> FE
```

PostgreSQL is the source of truth for documents, processing runs, normalized elements, chunks, conversations, traces, and evaluation data. Qdrant is a derived search index, while R2 stores original files and extracted binary assets.

## Technology stack

| Area | Planned technology |
|---|---|
| Frontend | Next.js and TypeScript |
| Backend | Python and FastAPI |
| Data validation | Pydantic |
| Relational database | PostgreSQL |
| ORM and migrations | SQLAlchemy and Alembic |
| Vector search | Qdrant |
| Object storage | Cloudflare R2 or S3-compatible storage |
| Queue and cache | Redis and Celery |
| File detection | libmagic |
| Parsing | Unstructured |
| PDF processing | Poppler |
| OCR | Tesseract |
| Chunk/document adapters | LangChain `Document` |
| Text embeddings | Sentence Transformers-compatible provider |
| Multimodal embeddings | CLIP-compatible provider |
| Generation | Provider abstraction with an initial provider such as Groq |
| Evaluation | Ragas and deterministic custom metrics |
| Local infrastructure | Docker Compose |

Provider names, model versions, vector dimensions, quotas, and costs must be confirmed during implementation rather than assumed by the application.

## Ingestion pipeline

```text
Upload
  -> validate signature, MIME, size, and checksum
  -> store original file
  -> create document and processing run
  -> enqueue background job
  -> detect format with libmagic
  -> partition document
  -> render or OCR PDF/image content
  -> normalize document elements
  -> extract assets and visual metadata
  -> route elements to content-aware chunkers
  -> optionally summarize retrieval representations
  -> create LangChain Document records
  -> generate embeddings
  -> index vectors and lexical data
  -> verify consistency
  -> mark document indexed
```

Table and image content are not flattened ambiguously. Tables preserve header and row relationships, while images retain page, asset, caption, dimensions, and nearby context.

## Planned API surface

The base API prefix is `/api/v1`.

### Documents

```text
POST   /documents
GET    /documents
GET    /documents/{document_id}
DELETE /documents/{document_id}
GET    /documents/{document_id}/status
POST   /documents/{document_id}/reprocess
```

### Ingestion inspection

```text
GET  /documents/{document_id}/elements
GET  /documents/{document_id}/chunks
GET  /documents/{document_id}/assets
GET  /documents/{document_id}/processing-runs
GET  /processing-runs/{run_id}
GET  /chunks/{chunk_id}
POST /documents/{document_id}/chunking-runs
```

### Retrieval and chat

```text
POST /conversations
GET  /conversations
GET  /conversations/{conversation_id}
DELETE /conversations/{conversation_id}
POST /conversations/{conversation_id}/messages
POST /retrieval/search
GET  /traces/{trace_id}
GET  /traces/{trace_id}/results
```

### Evaluation

```text
POST /evaluations/datasets
GET  /evaluations/datasets
POST /evaluations/experiments
GET  /evaluations/experiments
POST /evaluations/experiments/{experiment_id}/run
GET  /evaluations/runs/{run_id}
GET  /evaluations/runs/{run_id}/results
GET  /evaluations/compare
```

### System

```text
GET /health
GET /ready
GET /api/v1/system/capabilities
GET /api/v1/system/providers
```

These routes describe the target API. They should be implemented incrementally and only documented as available after implementation and testing.

## Repository layout

The planned repository follows a modular structure:

```text
apps/
└── web/                     # Next.js frontend

backend/
├── api/                     # FastAPI application
└── worker/                  # Celery ingestion and evaluation jobs

packages/
├── database/                # Models, migrations, repositories
├── parsers/                 # PDF, OCR, image, text, and office adapters
├── providers/               # Embeddings, storage, queue, reranker, and LLM adapters
├── rag-core/                # Chunking, retrieval, ranking, generation, and grounding
└── shared/                  # Shared schemas, constants, and exceptions

docs/
├── PLAN.md
├── ARCHITECTURE.md
├── IMPLEMENTATION.md
└── WORKFLOW.md

evaluation/
├── datasets/
├── benchmarks/
├── metrics/
└── regression/

tests/
├── integration/
├── e2e/
└── security/
```

## Security principles

WiseFlow is intended to process private and potentially sensitive documents. The implementation must enforce:

- Server-side authorization at every data boundary
- Document and asset access checks before retrieval or download
- MIME, file signature, size, page, and resource limits
- Private object storage
- Secrets outside source control
- Prompt-injection-resistant treatment of document contents
- Citation validation against actual generation context
- Worker and retriever isolation
- Audit-friendly logs without raw document content or secrets
- Safe deletion across PostgreSQL, Qdrant, and object storage

Additional requirements are documented in [SECURITY.md](SECURITY.md).

## Development approach

The project should be built in one vertical slice at a time. Early phases should provide a runnable foundation and tested integrations rather than placeholders across every future feature.

For each implementation phase:

1. Inspect existing code and conventions
2. Define module interfaces and failure behavior
3. Implement focused backend and frontend changes
4. Add migrations when schemas change
5. Add targeted unit and integration tests
6. Update environment and API documentation
7. Verify the working diff

The detailed delivery sequence is available in [IMPLEMENTATION.md](docs/IMPLEMENTATION.md).

## Testing strategy

Planned tests include:

- Domain tests for normalization, chunking, ranking, and citations
- API tests for validation and processing states
- Parser integration tests for text, PDF, scanned image, and table inputs
- Qdrant, PostgreSQL, Redis, and R2 integration tests
- Retrieval tests for exact terms, semantic queries, tables, images, and no-result cases
- Citation and grounding tests
- Cross-document access and security regression tests
- Evaluation repeatability tests

## Current documentation

- [Project structure and beginner's guide](docs/PROJECT_STRUCTURE.md)
- [Project plan](docs/PLAN.md)
- [System architecture](docs/ARCHITECTURE.md)
- [Implementation guide](docs/IMPLEMENTATION.md)
- [AI coding workflow](docs/WORKFLOW.md)
- [Security policy](SECURITY.md)

## Contributing

Before implementing a feature, read the project plan and architecture documents. Keep provider-specific code behind adapters, preserve PostgreSQL as the canonical source of truth, and do not expose a vector store or document asset directly from an API route.

## Phase 1 local setup

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- Docker Desktop or an equivalent Docker Compose runtime
- npm 10 or newer

### Install dependencies

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
npm install
```

### Configure the environment

Copy `.env.example` to `.env` and replace only the local secrets you choose to
change. Never commit `.env`.

### Start local infrastructure

```powershell
docker compose up -d postgres redis qdrant minio
```

The Compose stack provides PostgreSQL with pgvector, Redis, Qdrant, and
MinIO as an S3-compatible local storage service.

### Run migrations

```powershell
alembic -c backend/api/alembic.ini upgrade head
alembic -c backend/api/alembic.ini downgrade base
alembic -c backend/api/alembic.ini upgrade head
```

The migration commands verify upgrade and downgrade behavior. Run them against
a disposable development database.

### Start the applications

```powershell
uvicorn backend.api.app.main:app --reload --host 127.0.0.1 --port 8000
npm run dev:web
```

The API will be available at `http://127.0.0.1:8000`. The frontend will
normally be available at `http://localhost:3000`.

System endpoints:

- `GET /api/v1/health` reports process liveness.
- `GET /api/v1/ready` reports PostgreSQL, Redis, Qdrant, and object-storage
  readiness. A degraded dependency has no secrets or internal configuration
  details in the response.

### Verification commands

```powershell
npm run test:python
npm run lint:python
npm run format:python
npm run typecheck:python
npm run lint:web
npm run typecheck:web
npm run build:web
```
