# WiseFlow — System Architecture

## 1. Architectural style
A modular monolith with separately runnable web, API and worker processes. This keeps development and deployment manageable while separating request/response work from long-running document processing.

## 2. Main components
- **Web app:** Next.js + TypeScript. Renders upload, document inspection, chat, retrieval trace and evaluation.
- **API:** FastAPI. Authentication, authorization, validation, persistence, orchestration and read APIs.
- **Worker:** Python process for parsing, OCR, chunking, embedding and indexing.
- **PostgreSQL:** source of truth for users, workspaces, documents, elements, chunks, jobs, conversations and traces.
- **Qdrant:** derived dense vector index. It is rebuildable from PostgreSQL metadata and original source data.
- **Redis/queue:** optional job broker. Keep only if asynchronous workload requires it.
- **Private file storage:** local filesystem for development; replaceable with private object storage for deployment.
- **Model adapters:** interchangeable embedding and LLM providers.

## 3. High-level diagram

```mermaid
flowchart TD
  U[User] --> WEB[Next.js Web]
  WEB --> API[FastAPI]
  API --> DB[(PostgreSQL)]
  API --> QUEUE[Job Queue]
  QUEUE --> WORKER[Worker]
  WORKER --> FILES[(Private File Storage)]
  WORKER --> PARSE[Parser and OCR]
  PARSE --> ELEMENTS[Normalized Elements]
  ELEMENTS --> CHUNK[Heading-aware Chunker]
  CHUNK --> EMB[Local Embeddings]
  EMB --> VDB[(Qdrant)]
  CHUNK --> DB

  WEB -->|Question| API
  API --> RET[Retrieval Orchestrator]
  RET --> VDB
  RET --> DB
  RET --> LLM[LLM Provider Adapter]
  LLM --> API
  API --> WEB
```

## 4. Trust boundaries
- Browser is untrusted.
- Uploaded files and extracted document content are untrusted.
- LLM output is untrusted until schema and citation validation pass.
- Workspace membership and API authorization are trusted only after server-side validation.
- Qdrant payload filters are not a substitute for API authorization.
- External model providers are separate data processors; confidential data must not be sent without policy approval.

## 5. Request lifecycle
1. Browser sends authenticated request.
2. API validates identity and workspace membership.
3. API validates resource ownership and request schema.
4. API calls repository/service layer.
5. For long jobs, API creates a job and returns its ID.
6. Worker processes the job and persists stage events.
7. UI reads status from persisted events.
8. For chat, API orchestrates retrieval, context building, generation and citation validation.
9. API persists the retrieval trace, message and citations before returning the response.

## 6. Deployment direction
**Local development:** Docker Compose for PostgreSQL/Qdrant/Redis; API and worker run locally; web runs with the frontend dev server; embeddings and OCR run locally.

**Hybrid deployment:** keep confidential file storage, parsing, embeddings and databases in a controlled environment. Use a hosted LLM only when the workspace's data policy permits it. Provider adapters allow local inference to replace hosted inference.

Do not promise a zero-cost production deployment. Free-tier quotas, storage, sleeping behavior, concurrency and terms change. Verify current provider and host terms before deployment.

## 7. Reliability
- Worker tasks must be idempotent.
- Persist stage state and safe error codes.
- Retry transient provider/network failures with bounded backoff.
- Do not retry invalid files indefinitely.
- Re-indexing must be safe.
- PostgreSQL and original file storage need backup/restore plans.
- Qdrant should be rebuildable from stored chunk and embedding configuration.
