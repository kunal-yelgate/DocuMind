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
