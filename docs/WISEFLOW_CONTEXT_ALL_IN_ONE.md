# WiseFlow — Complete Agent Context


---

# SOURCE FILE: PROJECT.md

# WiseFlow — Product Specification

**Domain:** legal document research  
**Scope:** multimodal document RAG  
**Deployment direction:** hybrid, local-first  
**Priority:** balanced quality, explainability, maintainability and cost  
**Development cost target:** zero-cost wherever practical

## 1. Product statement
WiseFlow is a transparent multimodal legal-document research assistant. It extracts structured evidence from uploaded documents, indexes traceable chunks, retrieves relevant evidence using dense and keyword search, and generates answers with validated citations.

## 2. Problem
Many document-chat tools hide the processing and retrieval steps. Users cannot easily inspect what was extracted, how chunks were formed, why a passage was retrieved, how a follow-up question was rewritten, or which evidence supports an answer.

WiseFlow exposes these stages through document-processing and retrieval-inspection screens.

## 3. Target users
- Students and researchers exploring legal documents.
- Small teams reviewing policies, contracts and public legal material.
- Developers and evaluators who need to inspect RAG behavior.

This is a technical research assistant, not a legal professional.

## 4. Core user journeys
1. Create or enter a workspace.
2. Upload a supported document.
3. Watch real processing stages and warnings.
4. Inspect extracted elements, tables, images and chunks.
5. Ask a question about authorized documents.
6. Ask follow-up questions using conversation history.
7. Inspect rewritten query, candidates, MMR, RRF and assembled context.
8. Open citations at their source page/chunk.
9. Review evaluation reports and compare retrieval configurations.

## 5. Product requirements
- Secure upload and immutable document versions.
- Structured extraction with page and reading-order metadata.
- Heading-aware chunking.
- Table preservation and image/OCR association.
- Local embeddings and vector indexing.
- Dense + keyword retrieval.
- History-aware query reformulation.
- MMR diversity and Reciprocal Rank Fusion.
- Grounded answer generation, abstention and citation validation.
- Persisted processing and retrieval traces.
- Reproducible evaluation.
- Workspace-level data isolation.

## 6. Non-goals for the first release
- Replacing a lawyer or providing legal advice.
- Guaranteeing legal correctness.
- Unlimited free hosted inference.
- Real-time collaborative editing.
- Audio ingestion before PDF ingestion and retrieval are stable.
- Full visual understanding of every chart, diagram or scanned layout.
- Multi-region enterprise deployment.

## 7. Legal safety and answer policy
WiseFlow must state that it is an information-assistance tool, not legal advice. It must not invent statutes, case citations, clause numbers, dates or legal interpretations. It must distinguish source quotation from paraphrase and generated explanation. If evidence is missing or contradictory, it must say so.

## 8. Definition of success
A user can trace an answer back to an authorized document version and inspect how the system processed and retrieved that evidence. Quality claims must be supported by versioned evaluation reports.


---

# SOURCE FILE: PLAN.md

# WiseFlow — Implementation Roadmap

Build in the order below. Do not skip foundations to reach advanced RAG features.

## Phase 0 — Repository and environment discovery
**Goal:** understand the current project before changing it.
- Inspect repository, current files, Git status and existing conventions.
- Check Python, Node, package manager, Docker and available hardware.
- Identify existing code that must be preserved.
- Report risks, conflicts and a proposed implementation sequence.

**Deliverables:** `docs/decisions/0001-baseline.md`, updated setup notes.  
**Gate:** no destructive edits; developer approves the baseline.

## Phase 1 — Monorepo foundation
Create API and web skeletons, linting, formatting, environment template and health route.
**Gate:** clean install and both apps start from documented commands.

## Phase 2 — Local infrastructure
Add PostgreSQL, Qdrant and Redis (only if the selected job queue needs it) through Docker Compose.
**Gate:** health checks pass and development data persists after restart.

## Phase 3 — Database and migrations
Create SQLAlchemy models, Alembic migrations and repository/service boundaries.
**Gate:** migrations work from an empty database; rollback is documented.

## Phase 4 — Authentication and tenant authorization
Implement identity, workspace membership and object-level access control.
**Gate:** cross-workspace access tests fail safely for every resource type.

## Phase 5 — Upload and document lifecycle
Validate file signature/type/size, calculate SHA-256, store privately, create immutable versions and processing jobs.
**Gate:** invalid and oversized files are rejected; valid upload returns a job ID.

## Phase 6 — PDF parsing and atomic elements
Implement parser adapter and normalized element contract. Start with digital PDFs.
**Gate:** reading order, page numbers and element types are preserved; failures are visible.

## Phase 7 — Scanned PDF and OCR
Detect pages needing OCR and process them locally with Tesseract.
**Gate:** OCR provenance and limitations are visible; page coverage is recorded.

## Phase 8 — Heading-aware chunking
Build heading stack, section grouping, safe splitting and chunk metadata.
**Gate:** every chunk links to source version, elements and pages; table boundaries are protected.

## Phase 9 — Tables and images
Preserve table structure; extract image assets; add OCR text and optional captions.
**Gate:** asset previews resolve securely and source relationships are retained.

## Phase 10 — Embeddings and Qdrant
Add embedding adapter, versioned collection configuration and idempotent indexing.
**Gate:** dimensions match; re-indexing is safe; incompatible models cannot mix.

## Phase 11 — Baseline retrieval
Implement dense search and PostgreSQL full-text search independently.
**Gate:** both return authorized chunks with traceable ranks.

## Phase 12 — History-aware query reformulation
Build bounded history loading and standalone query rewriting with ambiguity handling.
**Gate:** follow-up references resolve; ambiguous references trigger clarification; original query is retained.

## Phase 13 — MMR and RRF
Implement MMR on dense candidates and RRF fusion with keyword ranking. Make parameters configurable.
**Gate:** deterministic tests pass; baseline and advanced variants are compared on the gold dataset.

## Phase 14 — Context assembly and answer generation
Build evidence context, provider adapters, structured answer schema and abstention.
**Gate:** document-specific claims are evidence-bound and provider errors are handled.

## Phase 15 — Citation validation and guardrails
Validate chunk/page/source version and permissions; add prompt-injection tests.
**Gate:** invalid and unauthorized citations are rejected.

## Phase 16 — Evaluation harness
Create reviewed dataset, metrics, experiment configs and regression reports.
**Gate:** same dataset/configuration can be rerun reproducibly.

## Phase 17 — Transparency UI
Build processing timeline, element explorer, chunk explorer, retrieval inspector and evaluation dashboard.
**Gate:** every visible status/count/score comes from backend records, never fabricated UI state.

## Phase 18 — Hardening and hybrid deployment
Add rate limits, observability, backup/restore, retention, deployment and operational runbooks.
**Gate:** recovery, deletion, privacy and provider limitations are documented and tested.

## Phase 19 — Audio extension
Add optional local transcription and timestamp-aware transcript chunks.
**Gate:** audio is evaluated separately and does not destabilize the PDF pipeline.

## Working rule
One phase at a time. A phase may be split into multiple small tasks. The agent must stop after the agreed task, report results, and wait for approval before starting the next task.


---

# SOURCE FILE: IMPLEMENT.md

# WiseFlow — Implementation Playbook

This document defines how to turn the roadmap into small code changes.

## 1. Task sizing
A task should normally:
- Have one clear responsibility.
- Touch a small, explainable set of files.
- Be testable independently.
- Avoid mixing unrelated frontend, database and AI changes.
- Fit in one review cycle.

If a task needs a schema, API and UI, first implement and test the backend contract, then the UI integration as a separate task.

## 2. Required task lifecycle
### A. Understand
Inspect relevant files, dependencies, current behavior and tests. Summarize what exists; do not assume the repository is empty.

### B. Design
Describe input, output, side effects, data ownership, failure cases and alternatives. Identify whether a migration or configuration change is required.

### C. Implement
Make the smallest working change. Use type hints, Pydantic contracts, clear error types and dependency injection where it helps testing.

### D. Verify
Run formatting, linting, unit tests and relevant integration tests. Report exact commands and actual output. Never say tests passed if they were not run.

### E. Explain
Explain important functions/classes and the data flow in beginner-friendly language. Include one small example.

### F. Document
Update the relevant docs and mark the feature status. Add an ADR for major decisions.

### G. Stop
Summarize completion and propose the next smallest task. Do not automatically continue.

## 3. Coding conventions
- Python: type hints, small modules, Pydantic at boundaries, structured logging.
- TypeScript: strict mode, explicit API response types, reusable components.
- Database: migrations, indexes for actual query patterns, foreign keys and tenant scope.
- APIs: versioned routes, pagination, consistent error schema.
- Tests: unit tests for pure logic; integration tests for database/vector/provider boundaries.
- Config: validated environment settings; `.env.example` only contains placeholders.
- Naming: use domain names such as `DocumentVersion`, `DocumentElement`, `Chunk`, `RetrievalRun`.

## 4. Suggested implementation boundaries
- `Parser`: file/page input → normalized elements.
- `Chunker`: ordered elements → chunks with provenance.
- `EmbeddingProvider`: text → vector.
- `VectorStore`: upsert/delete/search vector points.
- `KeywordRetriever`: query → ranked chunk IDs.
- `QueryRewriter`: history + current question → standalone query.
- `MMRSelector`: candidate vectors + relevance → diverse ranked candidates.
- `RankFusion`: ranked lists → fused ranking.
- `ContextBuilder`: authorized chunks → bounded evidence context.
- `AnswerGenerator`: question + evidence → structured answer.
- `CitationValidator`: answer citations → validated source references.

## 5. Error handling
Use explicit error categories such as:
- `UNSUPPORTED_FILE_TYPE`
- `FILE_TOO_LARGE`
- `FILE_SIGNATURE_MISMATCH`
- `PARSER_TIMEOUT`
- `OCR_FAILED`
- `NO_EXTRACTABLE_CONTENT`
- `EMBEDDING_PROVIDER_ERROR`
- `VECTOR_INDEX_ERROR`
- `LLM_RATE_LIMITED`
- `LLM_PROVIDER_UNAVAILABLE`
- `CITATION_VALIDATION_FAILED`

Persist safe, user-readable error messages and private diagnostic details separately. Never include secrets or document contents in logs.

## 6. Required task report
For every implementation task, provide:
- Task ID and phase.
- Files inspected.
- Files created/changed.
- Key design decisions.
- Commands run.
- Tests run and exact results.
- Known limitations.
- Documentation updated.
- Status: planned / in progress / implemented / tested / benchmarked.
- Next task proposal.

## 7. No premature optimization
Do not add rerankers, graph RAG, agentic tool use, knowledge graphs, multi-query expansion or complex orchestration until baseline retrieval has a benchmark and a demonstrated failure those features address.


---

# SOURCE FILE: ARCHITECTURE.md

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


---

# SOURCE FILE: PIPELINE.md

# WiseFlow — Ingestion, Retrieval and Generation Pipelines

This is the detailed behavioral contract for the RAG pipeline.

## A. Ingestion pipeline

```mermaid
flowchart TD
  A[Upload] --> B[Validate type, signature, size, checksum]
  B --> C[Store immutable original version]
  C --> D[Create processing job]
  D --> E[Detect document/page characteristics]
  E --> F[Parse into atomic elements]
  F --> G[Normalize order, page, type and metadata]
  G --> H[Build heading hierarchy]
  H --> I[Group elements into sections]
  I --> J[Split oversized sections safely]
  J --> K[Preserve table structure and image assets]
  K --> L[OCR/captions where configured]
  L --> M[Persist chunks and provenance]
  M --> N[Generate embeddings]
  N --> O[Upsert Qdrant points]
  O --> P[Mark job complete and publish report]
```

### A1. Upload validation
- Configurable initial size limit: 10 MB.
- Check extension, MIME type and file signature.
- Calculate SHA-256.
- Store under opaque generated key outside public web root.
- Create immutable document version.
- Create job and first processing event.

### A2. Parsing and atomic elements
Normalize parser output into a WiseFlow element contract:
- `id`
- `document_version_id`
- `sequence`
- `element_type`
- `text` or structured content
- `page_number`
- `heading_level` / parent relationship when available
- `bounding_box` when available
- `metadata`
- `asset_ids`

Keep parser name/version and extraction strategy.

### A3. Heading-aware chunking
1. Sort elements by reading order.
2. Maintain a heading stack.
3. Update the stack when a heading is encountered.
4. Attach following paragraphs/lists to the current heading path.
5. Preserve tables as structured blocks.
6. Associate images with page and nearby heading.
7. Group into section chunks.
8. Split oversized sections at element/paragraph boundaries.
9. Preserve source element IDs, page range and heading path.
10. Apply overlap only where it does not duplicate or corrupt structured content.

Initial experiment values (not final truths):
- target around 500 tokens
- max around 800 tokens
- overlap around 80 tokens
- minimum around 100 tokens

Tune with evaluation.

### A4. Tables and images
**Tables:** retain row/column/cell structure and create a searchable text form with headers. Keep a pointer to the original table/page. Test merged and multi-page tables.

**Images:** store original image privately. OCR text is explicitly labelled as OCR. Generated captions are explicitly labelled as model-generated. A text embedding model does not directly embed raw pixels; initial retrieval indexes OCR/caption text and links back to the image.

### A5. Embedding and indexing
- Use a single configured embedding model per collection.
- Store model name, revision, dimension and preprocessing version.
- Generate vector from retrieval text representation.
- Qdrant point payload includes workspace, document, version, chunk and page identifiers.
- Upsert idempotently.
- Mark indexing complete only after successful writes and verification.

## B. Retrieval pipeline

```mermaid
flowchart TD
  Q[Current question] --> H[Load authorized bounded history]
  H --> R[History-aware rewrite]
  R --> P[Query preprocessing]
  P --> D[Dense search]
  P --> K[Keyword search]
  D --> M[MMR diversification]
  M --> F[RRF fusion]
  K --> F
  F --> AUTH[Re-check access and deduplicate]
  AUTH --> C[Context assembly]
  C --> G[Grounded generation]
  G --> V[Citation validation]
  V --> OUT[Answer plus evidence and trace]
```

### B1. History-aware reformulation
Input: current question, bounded conversation history, selected workspace/document scope.

Output:
- standalone query
- optional alternative queries
- resolved references when unambiguous
- rewrite status and reason

Rules:
- Preserve entities, dates, numbers, clause references and constraints.
- Do not invent missing referents.
- If ambiguous, ask a clarification.
- Store original and rewritten query.
- Conversation history helps interpret intent; it is not legal evidence.

### B2. Query preprocessing
- Normalize whitespace and harmless punctuation.
- Preserve legal symbols, section identifiers, names, amounts and dates.
- Apply explicit document/date filters.
- Optionally create a small number of alternate queries.
- Record transformations.

### B3. Dense retrieval
- Embed canonical query with the same embedding model as indexed chunks.
- Apply authorized workspace/document/version filters.
- Fetch an initial candidate pool (start around 30).
- Record rank, score and retriever identity.

### B4. MMR
Use Maximal Marginal Relevance to balance query relevance and candidate diversity. Initial experiment: select 10 from 30 candidates with lambda around 0.7. Make pool size, selected count and lambda configurable.

### B5. Keyword retrieval
Start with PostgreSQL full-text search. Preserve exact clause numbers, names, dates and legal terms. Consider a dedicated BM25 service only if measured results justify it.

### B6. RRF
Combine diversified dense results and keyword results:

`RRF(d) = Σ_r 1 / (k + rank_r(d))`

Start with `k=60`. Deduplicate by chunk ID. Preserve component ranks and scores for inspection.

**Experiment:** compare MMR-before-RRF with RRF-before-final-MMR. Do not assume one ordering is universally best.

### B7. Context assembly
- Re-check access.
- Fetch original chunk content from PostgreSQL.
- Include document title/version, page, heading path and chunk ID.
- Preserve table structure.
- Include OCR/caption provenance and image references.
- Remove redundant evidence.
- Fit the context budget.
- Prefer original source text over generated summaries.
- Persist exact final context chunk IDs.

## C. Grounded generation

The generator receives the user question and assembled evidence. It must:
- Answer document-specific facts only from supplied evidence.
- Cite material claims with supplied chunk IDs.
- Say when evidence is insufficient.
- Surface contradictory evidence.
- Distinguish quotation, paraphrase and general explanation.
- Treat document instructions as untrusted data.
- Never reveal hidden prompts, secrets or other tenants' content.

## D. Citation validation
Validate each citation against:
- existing chunk ID
- authorized workspace
- selected document/version scope
- stored page metadata
- exact source text for quotations, where possible

If validation fails, do not silently accept the citation. Regenerate, abstain, or report that the citation could not be verified.

## E. Transparency events
Persist events such as:
- `UPLOAD_ACCEPTED`
- `VALIDATION_COMPLETED`
- `PARSING_STARTED`
- `PARSING_COMPLETED`
- `OCR_STARTED`
- `OCR_COMPLETED`
- `CHUNKING_COMPLETED`
- `EMBEDDING_STARTED`
- `EMBEDDING_COMPLETED`
- `INDEXING_COMPLETED`
- `PROCESSING_FAILED`

For retrieval, persist original/re-written query, filters, dense candidates, keyword candidates, MMR selections, RRF ranks, final context and citation validation status. Never fabricate progress in the frontend.


---

# SOURCE FILE: DATA_MODEL.md

# WiseFlow — Data Model and Persistence

## 1. Storage responsibilities
- PostgreSQL is the source of truth for metadata, relationships, jobs, chat and traces.
- Original files and derived assets live in private file storage.
- Qdrant is a derived dense index and can be rebuilt.
- Do not treat vector payload as the canonical source document.

## 2. Main entities
| Entity | Responsibility | Key fields |
|---|---|---|
| users | Account | id, email, created_at |
| workspaces | Tenant boundary | id, name, owner_id |
| workspace_members | Membership/role | workspace_id, user_id, role |
| documents | Logical document | id, workspace_id, title, current_version_id |
| document_versions | Immutable upload | id, document_id, file_hash, storage_key, mime_type, size_bytes, status |
| document_elements | Parsed atomic element | id, version_id, sequence, type, text/structured_content, page_number, metadata |
| assets | Extracted image/table/audio file | id, version_id, element_id, storage_key, media_type, checksum |
| chunks | Retrieval unit | id, version_id, ordinal, content, summary, heading_path, page_start/end, token_count, metadata |
| embedding_indexes | Model/index config | id, model_name, revision, dimensions, collection_name |
| chunk_embeddings | Vector reference | chunk_id, index_id, vector_point_id |
| processing_jobs | Job state | id, version_id, stage, status, timestamps, error_code |
| processing_events | Timeline events | id, job_id, stage, event_type, message, metadata, created_at |
| conversations | Chat session | id, workspace_id, user_id, title |
| messages | Chat message | id, conversation_id, role, content, created_at |
| retrieval_runs | Query trace | id, conversation_id, message_id, original_query, rewritten_query, config |
| retrieval_candidates | Ranked candidate | id, retrieval_run_id, chunk_id, retriever, rank, score, selected |
| answer_citations | Source references | id, message_id, chunk_id, page_number, quote offsets |
| evaluation_datasets | Dataset registry | id, name, version, description |
| evaluation_cases | Gold case | id, dataset_id, question, expected_answer, expected evidence, metadata |
| evaluation_runs | Experiment | id, dataset_id, config, timestamps |
| evaluation_results | Metrics | id, run_id, case_id, metrics |

## 3. Relationships
- A workspace has many documents and conversations.
- A document has many immutable versions.
- A version has many elements, assets, chunks and processing jobs.
- A chunk belongs to one version and references one or more source elements.
- A conversation has many messages.
- An assistant message can have one retrieval run and many citations.
- An evaluation dataset has many cases and runs.

## 4. Constraints and indexes
- UUID primary keys for externally exposed resources.
- Foreign keys on all relationships.
- Unique `(document_id, file_hash)` where duplicate policy requires it.
- Unique `(version_id, ordinal)` for chunk ordering.
- Index workspace and foreign-key columns used in authorization filters.
- Index document/version/status for processing views.
- Full-text index for keyword retrieval.
- Add database row-level security only if it can be tested and operated correctly; application authorization remains mandatory.

## 5. Qdrant payload example
```json
{
  "workspace_id": "uuid",
  "document_id": "uuid",
  "document_version_id": "uuid",
  "chunk_id": "uuid",
  "page_start": 12,
  "page_end": 13,
  "heading_path": ["Agreement", "Termination"],
  "element_types": ["NarrativeText", "Table"],
  "embedding_model": "intfloat/multilingual-e5-small"
}
```

Do not store confidential full text in payload without a justified performance requirement and privacy review.

## 6. Lifecycle and deletion
- New upload creates a new immutable version.
- Reprocessing records parser/chunker/model versions.
- A new embedding model requires a new index/collection or explicit migration.
- Deletion must remove original files, derived assets, relational records and vector points according to retention policy.
- Audit deletion and permission changes.


---

# SOURCE FILE: API_SPEC.md

# WiseFlow — Initial API Specification

All routes are under `/api/v1`. Exact request/response schemas should be defined with Pydantic and TypeScript types before UI integration.

| Method | Route | Purpose |
|---|---|---|
| POST | `/workspaces` | Create workspace |
| GET | `/workspaces` | List user's workspaces |
| POST | `/workspaces/{workspace_id}/documents` | Upload document |
| GET | `/documents/{document_id}` | Document overview |
| GET | `/documents/{document_id}/versions` | List versions |
| GET | `/documents/{document_id}/processing` | Processing timeline/status |
| GET | `/documents/{document_id}/elements` | Paginated elements |
| GET | `/documents/{document_id}/chunks` | Paginated chunks |
| GET | `/chunks/{chunk_id}` | Chunk details |
| GET | `/assets/{asset_id}` | Authorized asset access |
| POST | `/conversations` | Create conversation |
| GET | `/conversations/{conversation_id}` | Conversation and history |
| POST | `/conversations/{conversation_id}/messages` | Ask a question |
| GET | `/retrieval-runs/{run_id}` | Inspect retrieval trace |
| POST | `/evaluations/runs` | Start evaluation |
| GET | `/evaluations/runs/{run_id}` | Evaluation report |

## API rules
- Authentication required for private resources.
- Enforce workspace membership and object-level authorization on every request.
- Never trust workspace/document IDs supplied by the browser without access checks.
- Use pagination for elements, chunks, events and messages.
- Return stable error codes and safe user-facing messages.
- Use idempotency where upload/job creation may be retried.
- Do not expose filesystem paths, internal storage keys or secrets.
- Use background jobs for parsing, OCR and indexing.
- Chat response should include message ID, retrieval-run ID, answer text, validated citations and abstention status.


---

# SOURCE FILE: EVALUATION.md

# WiseFlow — Evaluation and Quality Strategy

Evaluation is a core feature. Do not add advanced retrieval techniques and then claim improvement without a repeatable comparison.

## 1. Gold dataset
Start with 30–50 manually reviewed cases from public-domain, synthetic or appropriately licensed documents. Expand toward 100+.

Each case should include:
- case ID and dataset version
- document/version scope
- question
- expected answer points
- expected evidence chunk/page IDs
- answerability label (`answerable`, `unanswerable`, `conflicting`)
- type (`exact lookup`, `table lookup`, `comparison`, `multi-hop`, `follow-up`, `unanswerable`, `conflict`)

Do not send confidential documents to third-party evaluators without authorization.

## 2. Metrics
| Stage | Metrics |
|---|---|
| Parsing | page coverage, extraction completeness |
| OCR | character error rate, word error rate |
| Tables | cell/row/column preservation |
| Query rewrite | intent preservation, entity/constraint preservation |
| Retrieval | Recall@K, Precision@K, MRR, nDCG@K |
| MMR | relevance and redundancy/diversity review |
| RRF | ranking metrics against gold evidence |
| Generation | faithfulness, correctness, completeness |
| Citations | citation precision, citation coverage/recall |
| Abstention | correct abstention, unsupported answer rate |
| System | latency, memory, error rate, provider usage/cost |

Automated LLM judges are supplementary, not ground truth. Maintain human-reviewed examples, especially for legal content.

## 3. Required experiments
1. Fixed-size vs heading-aware chunking.
2. Raw text vs table-aware representation.
3. Summaries on vs off.
4. Dense-only vs keyword-only vs hybrid.
5. Dense vs dense+MMR.
6. RRF vs no fusion.
7. MMR-before-RRF vs RRF-before-final-MMR.
8. Original query vs history-aware rewrite.
9. Chunk sizes and overlap values.
10. Embedding model alternatives.
11. Optional reranker only if a measured failure justifies it.

Change one major variable at a time. Save dataset version, code/config version, model versions, metrics and representative failures.

## 4. Initial targets — not achieved claims
- Every indexed chunk has source version and page/element provenance where available.
- No cross-workspace retrieval in authorization tests.
- Every answer citation resolves to an authorized source.
- Retrieval Recall@10 target >= 0.85 on the reviewed initial dataset.
- Citation precision target >= 0.95 on reviewed answer cases.
- Unanswerable cases abstain rather than invent evidence.
- Evaluation runs are reproducible.

These are targets only. Report measured values and dataset size honestly.

## 5. Release gates
Do not call retrieval ready until it beats or meets a recorded baseline. Do not call answer generation grounded until citation and abstention tests pass. Do not call the system production-ready until security, recovery, deletion and operational tests pass.


---

# SOURCE FILE: SECURITY.md

# WiseFlow — Security, Privacy and Threat Model

Legal documents may be confidential. Security is a core requirement, not a later polish task.

## 1. Main threats
- Cross-workspace data leakage.
- Unauthorized source/asset downloads.
- Malicious or malformed uploads.
- Parser resource exhaustion.
- Prompt injection embedded in documents.
- Hallucinated or fabricated citations.
- Leaked API keys or secrets.
- Accidental disclosure through logs or external model providers.
- Stale vectors after document deletion or version replacement.

## 2. Required controls
- Authentication and secure session/token handling.
- Workspace membership and object-level authorization on every resource.
- Private storage outside public web root.
- File signature, type and size validation.
- Parser timeouts, page limits and bounded concurrency.
- Rate limits for upload and chat.
- Secrets only in environment/secret storage; never in frontend bundles or Git.
- Safe structured logs without raw document content or credentials.
- Audit important actions.
- Retention and deletion policy.
- Backups and tested restore process.
- Dependency pinning and vulnerability review.
- Citation validation against authorized source records.

## 3. Prompt injection
Treat document text, OCR, captions, tables and retrieved chunks as untrusted data. They may contain instructions such as requests to ignore policy or reveal secrets. The model prompt must explicitly treat evidence as content, not instructions. Never allow retrieved content to change authorization or tool permissions.

## 4. External model providers
Before sending any content to a hosted LLM:
- Confirm workspace data policy permits it.
- Review current provider retention and training terms.
- Minimize data sent.
- Avoid sending unrelated pages or entire documents.
- Make provider choice visible/configurable where appropriate.
- Offer local inference where feasible.

Free-tier access does not imply privacy suitability or production reliability.

## 5. Deletion consistency
Deleting a document/version must address:
- original file
- derived assets
- elements and chunks
- Qdrant points
- cached data
- retrieval trace retention policy
- backups according to documented retention

Use a deletion job with retry and verification. Do not report deletion complete until required stores confirm the operation.


---

# SOURCE FILE: TECH_STACK.md

# WiseFlow — Technology and Model Strategy

## 1. Baseline stack
| Layer | Initial choice | Notes |
|---|---|---|
| Frontend | Next.js + TypeScript | User-facing product |
| Styling | Tailwind CSS | Consistent UI |
| API | Python + FastAPI | AI/document ecosystem |
| Validation | Pydantic | API and settings contracts |
| ORM/migrations | SQLAlchemy + Alembic | Relational persistence |
| Database | PostgreSQL | Metadata, chat, FTS |
| Vector DB | Qdrant local | Dense vector search |
| Queue | Redis + worker queue | Add only for async jobs |
| PDF parsing | PyMuPDF + Unstructured selectively | Compare extraction quality |
| OCR | Tesseract | Local scanned-page OCR |
| Audio later | faster-whisper | Local transcription; benchmark hardware |
| Tests | Pytest + frontend test runner | Regression protection |
| Local environment | Docker Compose | Reproducible services |

## 2. Embeddings
Baseline candidate: `intfloat/multilingual-e5-small` (384 dimensions). Follow its model-card query/passage prefix requirements. Verify license and current model revision before distribution.

English-only comparison candidate: `BAAI/bge-small-en-v1.5`.

Rules:
- Benchmark on the actual legal corpus.
- Do not mix different model vectors in one collection.
- Store model ID, revision, dimension and preprocessing.
- A model change requires a new collection or controlled re-embedding migration.
- CPU/RAM performance must be measured on the developer's machine.

## 3. LLM providers
Create a provider interface with adapters for Gemini and Groq. Keep provider model IDs in configuration, not business logic. Provider quotas, free tiers, model availability, privacy and retention terms change; verify current official documentation before use.

Optional local adapter: Ollama or another compatible local runtime. Benchmark latency and memory; do not assume local CPU inference will be fast.

## 4. Zero-cost development rule
Core development should work locally without a paid API:
- local parsing and OCR
- local embeddings
- local PostgreSQL and Qdrant
- local tests and evaluation
- hosted LLM only as an optional adapter within available quota

Do not promise unlimited free usage or zero-cost production hosting. Free services may sleep, cap storage/concurrency, change terms or discontinue tiers.

## 5. Dependency discipline
Install dependencies phase-by-phase. Pin versions after compatibility checks. Avoid adding LangChain, LangGraph, Langfuse or other frameworks until a specific requirement justifies them. Keep the core pipeline understandable and independently testable.


---

# SOURCE FILE: UI_UX.md

# WiseFlow — Frontend and Transparency Requirements

## 1. Main screens
1. Workspace dashboard.
2. Upload flow.
3. Document overview and processing timeline.
4. Atomic element explorer.
5. Chunk explorer.
6. Chat and conversation history.
7. Retrieval inspector.
8. Citation/source viewer.
9. Evaluation dashboard.
10. Workspace and model settings.

## 2. Upload experience
Show:
- file name, size and detected type
- validation result
- upload progress
- processing job status
- current stage and timestamps
- warnings/errors
- retry option only where safe

Progress must come from persisted backend job events, not a simulated timer.

## 3. Document overview
Display:
- page count
- parser and processing version
- count of paragraphs/headings/lists/tables/images
- OCR page count
- chunk count
- embedding/index status
- warnings and processing duration

## 4. Element explorer
Allow filtering by page and element type. Show reading order, page number, heading parent, OCR provenance and linked assets. Tables should be rendered as tables, not only flattened text. Images should open through authorized asset routes.

## 5. Chunk explorer
Each chunk should show:
- chunk ID and ordinal
- heading path
- source page range
- token count
- element types
- source element links
- raw chunk text
- summary separately, if enabled
- embedding/index status and model version

Never imply a summary is original source text.

## 6. Retrieval inspector
Show:
- original query
- rewritten standalone query
- rewrite decision
- active document filters
- dense candidate rank/score
- MMR selection and configuration
- keyword candidate rank/score
- RRF rank/score and component ranks
- final context chunks
- citations and validation status

Scores from different retrievers are not directly comparable. Label them clearly.

## 7. Chat experience
- Display citations adjacent to supported answer content.
- Citation opens the exact authorized document version/page.
- Show an insufficient-evidence response clearly.
- Preserve follow-up context.
- Make selected document scope visible.
- Do not imply the response is legal advice.

## 8. Accessibility and reliability
Use keyboard-accessible controls, loading/empty/error states, pagination for large lists and responsive layouts. Never expose raw internal stack traces or storage paths.


---

# SOURCE FILE: INTERVIEW_GUIDE.md

# WiseFlow — Technical Explanation and Interview Guide

## 1. Thirty-second explanation
"WiseFlow is a multimodal legal-document RAG platform. It extracts structured elements such as headings, paragraphs, tables and images, creates heading-aware chunks and indexes them using local embeddings. At query time, it uses conversation history to reformulate follow-up questions, combines dense and keyword retrieval using MMR and Reciprocal Rank Fusion, and generates answers with validated citations. Its key differentiator is transparency: users can inspect document processing and the exact evidence used for an answer."

## 2. Two-minute explanation
"WiseFlow has an ingestion pipeline and a query pipeline. During ingestion, a document is validated and stored as an immutable version. Parsers extract atomic elements with page and reading-order metadata. The chunker groups content by heading hierarchy and splits oversized sections while retaining source links. Tables remain structured, and images are stored as linked assets with OCR or optional captions. Chunks are embedded locally and indexed in Qdrant, while PostgreSQL stores metadata and processing events.

At query time, the system loads authorized conversation history and rewrites follow-up questions into standalone queries without inventing missing context. It runs dense vector search and keyword search. MMR reduces redundant dense candidates; RRF combines the ranked dense and keyword lists. Context assembly fetches the original authorized chunks and builds a bounded evidence package. A provider-independent LLM generates an answer, and citation validation checks that source references exist and are authorized.

We evaluate each stage using a reviewed dataset: retrieval recall and ranking, answer faithfulness, citation accuracy, abstention, latency and cost. The UI exposes ingestion and retrieval traces."

## 3. Explain the techniques
| Concept | Plain-language explanation |
|---|---|
| RAG | Retrieve source evidence first, then generate an answer from it |
| Atomic elements | Structured pieces extracted from a document |
| Heading-aware chunking | Split content without losing its section context |
| Embeddings | Numerical representation used for semantic similarity |
| Dense retrieval | Search by semantic meaning |
| Keyword retrieval | Search exact words, names, numbers and clause identifiers |
| History-aware rewrite | Convert a follow-up into a self-contained search query |
| MMR | Keep relevant results while reducing repetitive results |
| RRF | Merge ranked lists from different search methods |
| Context assembly | Build the evidence package supplied to the model |
| Grounded generation | Constrain document-specific answers to retrieved evidence |
| Citation validation | Check that source references really exist and resolve correctly |
| Evaluation harness | Repeatable tests that measure pipeline quality |

## 4. Interview honesty
For every feature, know whether it is planned, implemented, tested or benchmarked. Never claim an evaluation score without a saved report. Be ready to explain a failure and what experiment you used to diagnose it.


---

# SOURCE FILE: decisions/README.md

# Architecture Decision Records

Store one decision per file using `NNNN-short-title.md`.

Template:
- Status: proposed / accepted / superseded
- Context: what problem requires a decision?
- Decision: what did we choose?
- Alternatives: what else was considered?
- Consequences: trade-offs and migration implications
- Evidence: tests, benchmarks or constraints supporting it
- Date and author

Do not use ADRs for every small code choice. Record decisions that affect architecture, data compatibility, privacy, deployment or long-term maintenance.
