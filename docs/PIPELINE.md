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
