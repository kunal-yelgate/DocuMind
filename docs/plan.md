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
