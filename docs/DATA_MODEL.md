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
