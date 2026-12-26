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
