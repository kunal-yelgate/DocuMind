# Multimodal RAG with an Evaluation Harness --- Project Plan

**Document status:** Baseline project plan\
**Audience:** Project owner, developers, AI coding agents\
**Architecture style:** Modular monolith with a separately run
background worker\
**Initial operating model:** Single-user application, designed so
ownership boundaries can be extended later

------------------------------------------------------------------------

## 1. Project purpose

Build a document intelligence application that can ingest text and
multimodal documents, retrieve relevant evidence, answer questions with
traceable citations, and measure retrieval and answer quality through a
repeatable evaluation harness.

This is not merely a chatbot with a vector database. The project must
make the ingestion pipeline, chunking decisions, retrieval stages,
evidence selection, and evaluation results inspectable.

The system should support a user who uploads documents and asks
questions about their contents. The initial release is single-user. Do
not build multi-tenant billing, organization administration, or complex
role-based access control in the first version.

## 2. Problem statement

Basic RAG implementations often fail in predictable ways:

-   They flatten documents and lose headings, page boundaries, table
    structure, and image context.
-   They use one chunking strategy for every content type.
-   They treat all embeddings as if they shared the same vector space.
-   They retrieve semantically similar text but miss exact identifiers,
    figures, or table values.
-   They provide answers without showing which evidence was retrieved.
-   They have no reliable way to compare retrieval or generation
    changes.
-   They cannot explain why a particular answer was produced.

This project addresses those weaknesses through typed document elements,
content-aware chunking, separate text and image retrieval paths, hybrid
retrieval, traceability, and an evaluation harness.

## 3. Product goals

### Must achieve

1.  Accept supported documents and preserve the original uploaded file.
2.  Extract and normalize document elements with page and structural
    metadata.
3.  Handle text, tables, and images as distinct content types.
4.  Support configurable chunking strategies and preserve
    chunk-to-element relationships.
5.  Generate embeddings using clearly identified models and vector
    spaces.
6.  Retrieve relevant evidence through dense and lexical search.
7.  Fuse and optionally rerank candidates.
8.  Generate answers grounded in retrieved evidence, with citations to
    source documents and pages where available.
9.  Store retrieval traces so a developer can inspect the query,
    candidates, scores, and final context.
10. Run repeatable evaluation experiments against a versioned question
    set.
11. Expose useful processing status, errors, and system health.
12. Provide tests and documentation for each delivered increment.

### Should achieve

-   Query rewriting for conversational follow-up questions.
-   MMR-based diversity selection.
-   Table-aware and image-aware context assembly.
-   Evaluation comparisons across chunking, embedding, and retrieval
    configurations.
-   A UI for inspecting document elements, chunks, retrieval traces, and
    evaluation reports.

### Explicitly out of scope for the initial version

-   Multi-tenant SaaS, billing, team workspaces, and enterprise SSO.
-   Autonomous agents that execute arbitrary external actions.
-   Fine-tuning foundation models.
-   Training a custom embedding model from scratch.
-   Guaranteed zero-cost hosting or unlimited free inference.
-   Real-time collaborative editing.
-   Complex workflow orchestration beyond document processing and
    evaluation jobs.

## 4. Target user journey

1.  User opens the application.
2.  User uploads a supported file.
3.  Application validates the file and creates a document record.
4.  Background processing extracts content, normalizes elements,
    extracts assets, chunks content, creates embeddings, and indexes
    them.
5.  User sees processing status and any actionable errors.
6.  User opens chat and asks a question about uploaded documents.
7.  System retrieves relevant text, table, and/or image evidence.
8.  System assembles a bounded context and generates a grounded answer.
9.  User can inspect citations and, where available, open the source
    page or asset.
10. Developer can inspect the retrieval trace and run evaluation
    experiments.

## 5. Functional requirements

### 5.1 Document management

-   Upload and validate supported file types.
-   Enforce configurable file-size limits.
-   Compute a SHA-256 checksum for duplicate detection.
-   Store the original file in object storage.
-   Track processing state: `uploaded`, `queued`, `processing`,
    `indexed`, `failed`, `deleting`, `deleted`.
-   Allow document listing, detail view, status inspection,
    reprocessing, and deletion.
-   Deletion must clean up relational records, vector records, and
    stored assets safely.

### 5.2 Ingestion and normalization

-   Detect file type from content and metadata using `libmagic`; do not
    trust filename extension or client MIME headers alone.
-   Use a parser adapter so the parsing library can be replaced.
-   Partition PDF and office documents with Unstructured.
-   Use Poppler for PDF conversion/rendering and Tesseract for OCR of
    scanned or image-only pages.
-   Normalize parser output into an internal canonical element schema.
-   Preserve original parser metadata for debugging.
-   Preserve page number, sequence, section/title context, bounding box
    when available, and asset reference.
-   Chunk text by title/heading boundaries, starting a new chunk when
    the next heading begins.
-   Represent each resulting chunk as a LangChain `Document` at the
    indexing adapter boundary, retaining typed metadata.
-   Summarize text/table/image-derived retrieval representations when
    configured, but preserve canonical source content and summary
    provenance.
-   Record processing run version, stage, timestamps, statistics, and
    errors.
-   Make processing idempotent where practical; retries must not
    silently create duplicate indexes.

### 5.3 Chunking

Provide a strategy registry rather than hard-coding one strategy into
the pipeline.

Initial strategy candidates: - `by_title` - `fixed_size` - `recursive` -
`semantic` - `parent_child` - `table_aware` - `image_aware`

Do not run every strategy on every element. Route elements according to
type and strategy capability. Preserve table headers and row
relationships. Preserve image references and nearby captions. Persist
strategy name, version, and configuration for every chunking run.

### 5.4 Embeddings and indexing

Maintain separate embedding spaces:

-   **Text semantic space:** text chunks, table text representations,
    and text queries.
-   **Joint text-image space:** image assets and text queries encoded by
    the compatible text encoder from the same CLIP-style model family.

Never compare vectors from unrelated models or dimensions. Store model
name, model version, vector name, dimensions, and collection in index
metadata.

Use Qdrant for vector search. Use PostgreSQL full-text search as the
initial lexical retrieval implementation. Keep vector-store and
embedding providers behind interfaces.

### 5.5 Retrieval and generation

-   Preserve the original query.
-   Optionally rewrite conversational follow-ups into standalone
    queries.
-   Retrieve dense candidates.
-   Retrieve lexical candidates.
-   Optionally retrieve image candidates using the joint image-text
    space.
-   Apply configurable MMR to reduce redundancy.
-   Fuse ranked branches using Reciprocal Rank Fusion (RRF).
-   Optionally rerank with a cross-encoder.
-   Deduplicate using stable canonical identifiers.
-   Assemble context within a token budget.
-   Preserve content type, source document, page, section, and asset
    references.
-   Generate an answer that distinguishes supported evidence from
    missing information.
-   Return citations linked to retrieved evidence.
-   Store a trace of each stage and its configuration.

Do not claim that a citation supports a statement unless the cited
evidence was actually included in the generation context.

### 5.6 Evaluation harness

-   Support versioned evaluation datasets.
-   Each dataset item should contain a question and, where available,
    reference answer and relevant evidence identifiers.
-   Run a fixed dataset against a captured configuration.
-   Record retrieval and generation metrics separately.
-   Store metric values and per-item details.
-   Compare experiments using the same dataset version.
-   Keep metric definitions and evaluator versions explicit.

Potential metrics: - Retrieval: Recall@K, Precision@K, MRR, nDCG@K, hit
rate. - Answer quality: faithfulness, answer relevancy, context
precision, context recall. - Engineering: latency by stage, token usage,
failure rate, indexing throughput. - Citation quality: citation coverage
and citation-to-evidence validity using custom checks.

Ragas may be used for selected RAG metrics, but do not treat a single
aggregate score as proof of system quality. Include deterministic
retrieval metrics and inspect representative failures.

## 6. Non-functional requirements

-   **Reliability:** failed jobs must have visible errors and safe retry
    behavior.
-   **Observability:** log request/job identifiers and stage timings;
    persist retrieval traces.
-   **Security:** validate uploads, keep secrets out of source control
    and logs, restrict file access, and validate user-supplied filters.
-   **Maintainability:** modular boundaries, typed interfaces,
    migrations, tests, and documented decisions.
-   **Reproducibility:** persist parser, chunker, embedding, retrieval,
    prompt, and evaluator versions/configurations.
-   **Performance:** use background jobs for long-running ingestion and
    evaluation; avoid blocking API requests on heavy parsing.
-   **Cost awareness:** support local/open-source components and
    provider adapters, but document quotas and likely costs.

## 7. Success criteria

The project is successful when:

1.  A supported document can be uploaded, processed, indexed, queried,
    and deleted end to end.
2.  Answers cite actual retrieved evidence and do not fabricate page
    references.
3.  Developers can inspect normalized elements, chunks, assets, and
    retrieval traces.
4.  A versioned evaluation dataset can be run repeatedly.
5.  A configuration change can be compared against a baseline using the
    same dataset.
6.  Tests cover core domain logic, integrations, API behavior, and
    critical pipeline paths.
7.  Setup and operational instructions allow another developer to run
    the project.

## 8. Delivery phases

  -----------------------------------------------------------------------
  Phase                   Name                    Main outcome
  ----------------------- ----------------------- -----------------------
  0                       Repository discovery    Existing repo
                          and decisions           understood; scope and
                                                  decisions recorded

  1                       Foundation              Frontend, FastAPI,
                                                  PostgreSQL, migrations,
                                                  Redis, Qdrant/R2
                                                  adapters, health checks

  2                       Document ingestion      Upload, file
                          foundation              validation, parser
                                                  adapter, normalized
                                                  elements, processing
                                                  jobs

  3                       Multimodal processing   Assets, tables,
                          and indexing            chunking registry,
                                                  embeddings, Qdrant and
                                                  lexical indexing

  4                       Retrieval engine        Query processing,
                                                  dense/sparse retrieval,
                                                  MMR, RRF, optional
                                                  reranking, traces

  5                       Grounded chat           Conversation history,
                          experience              context assembly,
                                                  answer generation,
                                                  citations, streaming

  6                       Evaluation harness      Datasets, metrics,
                                                  experiment runs,
                                                  comparison reports

  7                       Hardening and           Security,
                          deployment              observability,
                                                  recovery, performance,
                                                  deployment and final
                                                  documentation
  -----------------------------------------------------------------------

Each phase must end with a working, tested, documented increment. A
phase is not complete because code has been generated.

## 9. Product principles

-   Build the smallest complete vertical slice before adding advanced
    features.
-   Prefer explicit interfaces and recorded configurations over hidden
    magic.
-   Keep PostgreSQL as the source of truth for application metadata.
-   Keep original files and large binary assets in object storage.
-   Keep vectors in Qdrant; do not use Qdrant payloads as a replacement
    for relational storage.
-   Make every important pipeline stage inspectable.
-   Treat evaluation as a product capability, not a final optional
    add-on.
-   Never silently downgrade a multimodal request to text-only
    processing.
-   Be honest about unsupported file types, model limitations, and
    provider quotas.

## 10. Definition of done for every phase

A phase is complete only when: - Acceptance criteria are met. - Relevant
automated tests pass. - Failure paths have been considered. - Database
migrations are included where needed. - API contracts and environment
variables are documented. - Logs are useful and do not expose secrets or
document contents unnecessarily. - The README or relevant docs are
updated. - The implementation summary lists files changed, commands run,
test results, known limitations, and next phase prerequisites.
