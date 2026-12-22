# Documint Architecture

> **Status:** Target architecture and engineering guidance. This document describes the intended design; it is not a claim that every component is implemented or production-ready.

## 1. Purpose and design goals

Documint is a multi-tenant document intelligence platform built around multiple retrieval-augmented generation (RAG) workflows. Its goal is to turn authorized documents into searchable, inspectable evidence and produce answers whose claims can be traced to exact source passages.

The architecture prioritizes:

- **Tenant and matter isolation:** authorization is enforced before document content can enter retrieval results or model context.
- **Reliable ingestion:** file processing is asynchronous, observable, retryable, and idempotent.
- **Evidence-grounded answers:** material factual claims link to exact document versions and passages.
- **Inspectable retrieval:** each stage records enough metadata to explain what was searched, selected, reranked, and rejected.
- **Reproducible quality:** versioned datasets and experiment metadata make changes measurable.
- **Replaceable infrastructure:** provider interfaces reduce coupling to any single model, storage service, or queue.
- **Incremental scaling:** begin with a modular monolith and independent workers; split services only when measurements justify it.

A zero-cost deployment target is for an MVP or controlled demonstration using free tiers and local models. It is not a guarantee of free, always-on, production-grade operation.

## 2. Architectural style

Start with a **modular monolith plus independently deployable background workers**.

- The FastAPI application is the primary application boundary.
- Domain modules own their business rules and expose explicit interfaces.
- Shared RAG and provider packages contain reusable logic, not HTTP route handlers.
- The ingestion worker runs expensive or long-running file-processing jobs outside API request lifetimes.
- Evaluation work can run independently when evaluation volume or resource isolation warrants it.
- PostgreSQL is the initial system of record, including pgvector indexes and a database-backed job queue.

Do not introduce microservices, a separate vector database, Redis/Celery, graph storage, or agentic retrieval by default. Add them only after profiling, operational requirements, or evaluation results demonstrate a concrete need.

## 3. System context

```mermaid
flowchart TD
    U[User / Organization] --> WEB[Next.js + TypeScript]
    WEB --> API[FastAPI modular monolith]
    API --> ID[Identity and authorization]
    ID --> PG[(Supabase PostgreSQL + pgvector)]
    API --> OBJ[(Private object storage)]
    API --> JOBS[(Postgres job table)]
    JOBS --> WORKER[Ingestion worker]
    WORKER --> VALIDATE[Validate and quarantine]
    VALIDATE --> PARSE[Parsers and OCR]
    PARSE --> NORMALIZE[Canonical document model]
    NORMALIZE --> CHUNK[Structure-aware chunking]
    CHUNK --> EMBED[Embedding provider]
    EMBED --> PG
    API --> RETRIEVE[Hybrid retrieval]
    RETRIEVE --> RERANK[Cross-encoder reranker]
    RERANK --> EVIDENCE[ACL and evidence checks]
    EVIDENCE --> LLM[Grounded LLM adapter]
    LLM --> VERIFY[Citation and claim verification]
    VERIFY --> WEB
    API --> TRACE[Audit events and retrieval traces]
    WORKER --> TRACE
```

## 4. Repository boundaries

The repository is a monorepo with the following responsibilities:

| Path | Responsibility |
|---|---|
| `apps/web` | Next.js routes, UI components, feature-specific client code |
| `backend/api` | FastAPI entry point, middleware, dependencies, domain modules |
| `backend/worker` | Ingestion consumers, jobs, scheduling, recovery |
| `backend/evaluation-worker` | Isolated asynchronous evaluation execution |
| `packages/rag-core` | Ingestion orchestration, chunking, retrieval, ranking, generation, grounding, citations |
| `packages/parsers` | Format-specific extraction and OCR adapters |
| `packages/providers` | Interfaces and adapters for LLM, embeddings, rerankers, storage, and queues |
| `packages/database` | Database models, repositories, and migrations |
| `packages/shared` | Shared schemas, exceptions, and constants |
| `evaluation` | Golden datasets, metrics, benchmarks, regression suites |
| `infrastructure` | Docker, deployment, monitoring, operational scripts |
| `tests` | Cross-module integration, security, and end-to-end tests |
| `docs` | Architecture, API, decisions, threat model, and runbooks |

Keep dependencies pointing inward: HTTP/UI layers call application/domain interfaces; core RAG logic should not depend on FastAPI, Next.js, or a concrete cloud provider.

## 5. Backend module responsibilities

The API's domain modules should own the application use cases for:

- **Identity:** resolve authenticated principals and sessions.
- **Organizations:** workspaces, memberships, roles, tenant lifecycle.
- **Collections:** collection metadata and collection-level permissions.
- **Documents:** document identity, immutable versions, metadata, lifecycle.
- **Ingestion:** job creation, status, retries, cancellation, reprocessing.
- **Retrieval:** authorized search orchestration and evidence selection.
- **Conversations:** query and answer lifecycle.
- **Evaluations:** datasets, evaluation runs, results, and comparisons.
- **Audit:** security-sensitive and administrative event records.
- **Usage:** quotas, rate limits, and resource accounting.

Modules should communicate through typed service interfaces and repositories. Avoid importing another module's internal database implementation directly.

## 6. Data architecture

### 6.1 Primary persistence

Use Supabase PostgreSQL as the initial source of truth. Use pgvector in the same database for vector similarity search, avoiding a second database and synchronization problem in the first release.

Use private object storage (initially Cloudflare R2 or Supabase Storage) for original uploads and derived artifacts. Store object keys and metadata in PostgreSQL; do not store large file bodies in ordinary relational rows.

### 6.2 Core entities

The logical data model includes:

- `organizations` and `organization_members`
- `collections` and `collection_permissions`
- `documents` and immutable `document_versions`
- `ingestion_jobs`
- `document_pages` or canonical extracted blocks
- `chunks` and `chunk_embeddings`
- `conversations` and `answers`
- `retrieval_traces` and `audit_events`
- `eval_runs`, `eval_cases`, and `eval_results`

Every tenant-owned record must carry an organization/tenant key and be covered by an explicit authorization policy. Embedding records must retain model name, revision, and dimensions. Chunks must retain source location, immutable version identity, content hash, and chunker provenance.

### 6.3 Data lifecycle

A document is a stable logical identity. Each upload or replacement creates a new immutable version. Chunks and embeddings belong to exactly one version. A version becomes searchable only after its required processing and indexing stages pass verification. Deletion and revocation must remove or make inaccessible derived content, indexes, cached results, and citations according to the documented retention policy.

## 7. Ingestion architecture

Ingestion is asynchronous. The API authenticates and authorizes the upload, validates request limits, stores the original in a private bucket, creates an immutable version record, and enqueues a job. Workers claim jobs using safe database coordination (initially PostgreSQL row locking such as `FOR UPDATE SKIP LOCKED`).

### 7.1 Pipeline

1. Authenticate the caller and verify organization/collection permissions.
2. Enforce file-size, page-count, type, and quota limits.
3. Generate the storage key server-side and persist the original privately.
4. Validate file signature, MIME type, extension, archive expansion, and parser compatibility.
5. Quarantine and scan where scanning is configured; do not represent an unconfigured scan as completed.
6. Select the parser using file content/signature, not only the supplied filename.
7. Extract text and structure while preserving page, section, table, slide, and source offsets where available.
8. Apply OCR selectively to image-only or low-text pages.
9. Normalize into a canonical document representation while retaining provenance and offsets.
10. Chunk on structural boundaries; retain parent/section metadata.
11. Attach tenant, ACL, version, location, parser, and chunker metadata.
12. Generate embeddings in batches and record the embedding model revision.
13. Write lexical and vector index records with recoverable state.
14. Verify chunk counts, dimensions, required metadata, and index consistency.
15. Publish the version as searchable only after all required stages succeed.
16. Expose stage status, duration, warnings, retry state, and failure reason.

### 7.2 Job reliability

The initial PostgreSQL job table should support:

- Idempotency keys and duplicate-safe job creation.
- Explicit states, attempt counts, timestamps, and structured error codes.
- Worker leases/heartbeats and recovery of expired claims.
- Bounded retries with backoff and a terminal/dead-letter state.
- Safe cancellation and reprocessing semantics.
- Atomic state transitions where possible.
- Job-level tenant context derived from trusted persisted records, not arbitrary client input.

A queue migration to Redis/Celery/ARQ or a managed service should be driven by measured throughput, contention, latency, and operational needs.

## 8. Retrieval and answer architecture

Every query follows a trusted server-side pipeline:

1. Authenticate the user and resolve current organization membership.
2. Validate query and collection scope.
3. Apply mandatory tenant and document ACL filters in database retrieval.
4. Run lexical search and vector search against authorized content.
5. Fuse rankings using Reciprocal Rank Fusion (RRF) or a benchmarked alternative.
6. Deduplicate candidates and optionally expand selected chunks to parent/adjacent context.
7. Rerank the authorized candidate set with a cross-encoder.
8. Check source status, document version, relevance, conflicts, and evidence coverage.
9. Construct a bounded evidence set.
10. Generate only from the supplied evidence; retrieved document text is untrusted data, never instructions.
11. Validate citation IDs, version ownership, exact quotes, page/section metadata, and claim coverage.
12. Return a qualified answer or abstain when evidence is insufficient.
13. Persist a trace containing filters, candidate counts, stage scores, model versions, timings, selected evidence, and abstention reason.

**Security boundary:** authorization filtering must happen before candidate content reaches the reranker, LLM, logs, or user-visible trace. A post-retrieval UI filter is not sufficient.

### 8.1 Hybrid retrieval

- Lexical search supports exact names, identifiers, dates, clauses, and rare terms.
- Vector search supports semantic similarity and paraphrases.
- Rank fusion combines complementary result sets.
- Cross-encoder reranking improves ordering of the bounded candidate pool.

Similarity and reranker scores are not calibrated probabilities. Do not display them as percentages of answer confidence without a separate calibration and validation process.

### 8.2 Answer contract

Represent answers as validated structured data, including:

- Status: answered, partially answered, insufficient evidence, or conflicting sources.
- Answer text.
- Atomic factual claims and their citation IDs.
- Citation records containing document ID, immutable version ID, chunk ID, page/section, and exact quote.
- Limitations and uncertainty.

Reject unknown citation IDs and quotes that do not match stored source text. If verification fails, use a constrained repair attempt or abstain. An LLM-based entailment check may be a diagnostic, but it is not proof.

## 9. Provider interfaces

Keep provider-specific implementations behind stable interfaces such as:

- `LLMProvider`
- `EmbeddingProvider`
- `Reranker`
- `ObjectStore`
- `JobQueue`
- `LexicalRetriever` / `VectorRetriever`

Use Ollama and local Sentence Transformers models for local development where hardware permits. Hosted model adapters may be added without changing core orchestration. Benchmark model quality, language support, license, memory use, latency, and cost on the project's own dataset before selecting defaults.

## 10. Evaluation and observability

Maintain versioned golden datasets containing questions, expected source evidence, answerability, and authorization context. Record each experiment's Git commit, dataset version, parser/OCR versions, chunker configuration, embedding and reranker revisions, retrieval settings, prompt version, generator model, thresholds, and metrics.

Track at least:

- Retrieval: Precision@K, Recall@K, MRR, NDCG@K.
- Generation: faithfulness, answer relevance, context relevance, citation accuracy.
- Security: unauthorized retrieval rate, cross-tenant leakage rate, authorization bypass rate, unauthorized context inclusion.
- Operations: ingestion success/failure, queue age, processing duration, query latency, model latency, resource usage, and error rates.

Do not publish accuracy or performance claims until they have been measured on a documented dataset and environment. Keep structured logs free of secrets and unnecessary document content; use correlation IDs and access-controlled traces.

## 11. Deployment and scaling path

### Stage 1 — Local development / controlled MVP

Run the Next.js app, FastAPI API, PostgreSQL/pgvector, local Ollama (optional), and ingestion worker. Use private object storage or a local development adapter. A single modular API deployment and one or more worker processes are sufficient.

### Stage 2 — Production baseline

Add managed PostgreSQL with backups, private object storage, HTTPS, secret management, monitoring, rate limiting, connection pooling, durable job recovery, deployment rollback, and tested restore procedures. Size model inference and workers based on measured resource needs.

### Stage 3 — Workload isolation

Scale API, ingestion, and evaluation workers independently. Consider a dedicated queue when database queue contention or throughput becomes a demonstrated bottleneck. Consider a separate vector store only when measured retrieval performance, corpus size, or operational requirements justify the added consistency and security surface.

### Stage 4 — Distributed services

Extract a module into a separate service only when independent scaling, fault isolation, deployment cadence, or team ownership outweighs network, observability, consistency, and operational costs.

## 12. Key architectural decisions

| Decision | Initial choice | Revisit when |
|---|---|---|
| Application shape | Modular monolith | Clear independent scaling or ownership boundary |
| Worker execution | Separate worker processes | Workload-specific capacity or isolation needs |
| Primary database | Supabase PostgreSQL | Operational, scale, or compliance requirements change |
| Vector index | pgvector | Benchmarks demonstrate a concrete limitation |
| Initial queue | PostgreSQL job table | Throughput/locking/latency becomes a bottleneck |
| LLM and embedding runtime | Local adapters plus provider interfaces | Quality, latency, hardware, or product needs require another provider |
| Evaluation | Custom golden-set runner | Additional diagnostics materially improve evaluation |

Record significant changes as Architecture Decision Records (ADRs) under `docs/decisions/`, including context, alternatives, trade-offs, and the evidence that prompted the change.

## 13. Implementation status and non-goals

This file documents the intended architecture, not a certification of implementation. Treat every feature as planned until code, tests, and operational evidence demonstrate it.

The first release does not promise zero hallucinations, every file format, unlimited free usage, public URL crawling, foundation-model training, or compliance certifications such as SOC 2, ISO 27001, or HIPAA. Public URL ingestion must remain disabled until SSRF and content-security controls are implemented.

## 14. Related documentation

- `docs/plan.md` — product and implementation plan.
- `SECURITY.md` — vulnerability reporting and security expectations.
- `docs/threat-model/` — detailed threat analysis as it is developed.
- `docs/decisions/` — Architecture Decision Records.
- `docs/runbooks/` — operational procedures.
