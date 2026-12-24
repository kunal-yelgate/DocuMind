# Production-Grade RAG System
### Secure, Scalable & Privacy-Preserving Document Intelligence

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-Frontend-black.svg)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-blue.svg)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A production-oriented Retrieval-Augmented Generation (RAG) system designed to transform unstructured documents into searchable, contextual knowledge while maintaining data isolation, access control, and answer traceability.

The system combines document ingestion, intelligent chunking, embedding generation, hybrid retrieval, reranking, context construction, and LLM-based generation to provide accurate, source-grounded responses.

> **Core principle:** A document should only be retrievable by users who are explicitly authorized to access it.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [RAG Pipeline](#rag-pipeline)
- [Technology Stack](#technology-stack)
- [Security Architecture](#security-architecture)
- [Project Structure](#project-structure)
- [API Design](#api-design)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Evaluation Framework](#evaluation-framework)
- [Testing Strategy](#testing-strategy)
- [Deployment Architecture](#deployment-architecture)
- [Development Roadmap](#development-roadmap)
- [Engineering Principles](#engineering-principles)
- [License](#license)

---

## Overview

Traditional document management systems make information storage easy but information retrieval difficult.

Users often need to manually search through hundreds of pages to find relevant information.

This project addresses that problem using Retrieval-Augmented Generation.

Instead of relying entirely on an LLM's internal knowledge, the system retrieves relevant information from authorized documents and uses that information to generate contextual answers.

### How It Works

1. Users upload documents.
2. Documents are validated and processed.
3. Text is extracted and divided into meaningful chunks.
4. Embeddings are generated for each chunk.
5. Chunks and metadata are indexed in a vector database.
6. Users submit natural-language questions.
7. The retrieval engine searches only authorized document collections.
8. Relevant passages are reranked and supplied to the LLM.
9. The system generates an answer with source citations.

---

## Problem Statement

Building a reliable RAG system involves challenges beyond connecting an LLM to a vector database.

This project focuses on the following engineering problems:

- Retrieval accuracy: Finding relevant information from large document collections.
- Hallucination reduction: Grounding generated answers in retrieved evidence.
- Data isolation: Preventing information from one matter or tenant from appearing in another matter's results.
- Access control: Ensuring that authorization is enforced before retrieval.
- Traceability: Providing document and page-level source references.
- Scalability: Supporting growing document collections and concurrent requests.
- Evaluation: Measuring retrieval and generation quality instead of relying on subjective responses.

---

## Key Features

### 1. Document Ingestion

- PDF and supported document processing.
- File validation and metadata extraction.
- Text extraction and normalization.
- Configurable chunking strategies.
- Document processing status tracking.
- Duplicate document detection.

### 2. Intelligent Retrieval

- Semantic search using vector embeddings.
- Keyword-based retrieval.
- Hybrid search combining semantic and lexical retrieval.
- Metadata filtering.
- Optional reranking of retrieved chunks.
- Configurable retrieval parameters.

### 3. Context-Aware Generation

- Context construction from retrieved passages.
- LLM-based answer generation.
- Source-grounded responses.
- Citation generation.
- Configurable context limits.
- Abstention when sufficient evidence is unavailable.

### 4. Privacy and Authorization

- User authentication.
- Matter-level authorization.
- Tenant and document access isolation.
- Server-side authorization enforcement.
- Retrieval metadata filtering.
- Protection against cross-matter information leakage.

### 5. Evaluation and Observability

- Retrieval quality evaluation.
- Answer relevance evaluation.
- Faithfulness evaluation.
- Citation correctness checks.
- Latency tracking.
- Token usage monitoring.
- Security regression tests.

---

## System Architecture

```mermaid
flowchart TD
    U[User] --> FE[Next.js Frontend]
    FE --> API[FastAPI Backend]
    API --> AUTH[Authentication & Authorization]
    AUTH --> ING[Document Ingestion]
    AUTH --> RET[Query & Retrieval Engine]

    ING --> PARSE[Document Parser]
    PARSE --> CHUNK[Chunking Engine]
    CHUNK --> EMB[Embedding Model]
    EMB --> VDB[(Vector Database)]
    CHUNK --> META[(Document Metadata)]

    RET --> FILTER[Access-Control Filter]
    FILTER --> SEARCH[Hybrid Retrieval]
    SEARCH --> RERANK[Reranking]
    RERANK --> CTX[Context Builder]
    CTX --> LLM[LLM]
    LLM --> RESP[Answer + Citations]
    RESP --> FE
```

### Architectural Components

| Component | Responsibility |
|---|---|
| Frontend | User interface and document interaction |
| API Layer | Request validation and orchestration |
| Authentication | User identity verification |
| Authorization | Matter and document permissions |
| Ingestion Engine | Document processing |
| Chunking Engine | Text segmentation |
| Embedding Service | Vector representation |
| Vector Database | Similarity search |
| Retrieval Engine | Relevant context selection |
| Reranker | Improve retrieval relevance |
| Generation Engine | Context-grounded answer generation |
| Evaluation Engine | Measure system quality |

---

## RAG Pipeline

### Document Ingestion Pipeline

```text
Document Upload
      |
      v
File Validation
      |
      v
Document Parsing
      |
      v
Text Extraction
      |
      v
Text Cleaning
      |
      v
Chunking
      |
      v
Embedding Generation
      |
      v
Metadata Attachment
      |
      v
Vector Indexing
      |
      v
Document Ready
```

### Query Processing Pipeline

```text
User Question
      |
      v
Authentication
      |
      v
Authorization Check
      |
      v
Query Processing
      |
      v
Hybrid Retrieval
      |
      v
Metadata / ACL Filtering
      |
      v
Reranking
      |
      v
Context Construction
      |
      v
LLM Generation
      |
      v
Citation Validation
      |
      v
Final Response
```

**Important security requirement:** Access restrictions must be enforced inside the trusted backend retrieval path. Unauthorized documents must never enter the model context.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, TypeScript |
| UI | React |
| Backend | Python, FastAPI |
| API Validation | Pydantic |
| Database | PostgreSQL |
| Vector Search | PostgreSQL + pgvector |
| Embeddings | Configurable local embedding model |
| LLM | Ollama / Configurable LLM provider |
| Document Processing | PyMuPDF and document parsers |
| Authentication | Secure authentication provider |
| Testing | Pytest |
| API Documentation | OpenAPI / Swagger |
| Containerization | Docker |
| Version Control | Git and GitHub |

Technology choices are configurable and may evolve as the system develops.

---

## Security Architecture

Privacy is a core architectural requirement, not an optional feature.

### Matter-Level Authorization

Each document and chunk should contain the appropriate ownership and authorization metadata.

Example metadata:

```json
{
  "document_id": "doc_001",
  "tenant_id": "tenant_001",
  "matter_id": "matter_001",
  "uploaded_by": "user_001",
  "access_level": "restricted"
}
```

### Security Requirements

- Verify identity on protected endpoints.
- Check matter-level permissions on every request.
- Apply authorization filters before retrieving document content.
- Never trust client-supplied tenant or matter identifiers without server-side validation.
- Prevent cross-matter retrieval.
- Validate document uploads.
- Protect API credentials and secrets.
- Avoid exposing sensitive document content in application logs.
- Apply database-level isolation where appropriate.
- Test authorization bypass and data leakage scenarios.

### Security Testing Scenarios

| Scenario | Expected Result |
|---|---|
| User accesses an authorized matter | Allowed |
| User accesses an unauthorized matter | Denied |
| User changes a matter ID manually | Denied |
| User searches across unauthorized matters | No unauthorized results |
| Unauthorized chunks appear in context | Test failure |
| User requests another tenant's document | Denied |

---

## Project Structure

```text
production-rag/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   └── lib/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── ingestion/
│   │   │   ├── chunking/
│   │   │   ├── embeddings/
│   │   │   ├── retrieval/
│   │   │   ├── reranking/
│   │   │   └── generation/
│   │   ├── repositories/
│   │   ├── security/
│   │   ├── evaluation/
│   │   ├── workers/
│   │   └── main.py
│   │
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── security/
│   │   └── evaluation/
│   │
│   └── requirements.txt
│
├── infrastructure/
│   ├── docker/
│   └── database/
│
├── evaluation/
│   ├── datasets/
│   ├── metrics/
│   └── reports/
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── security.md
│   └── deployment.md
│
├── scripts/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

---

## API Design

Proposed REST API endpoints:

### Documents

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents/upload` | Upload a document |
| GET | `/api/v1/documents` | List authorized documents |
| GET | `/api/v1/documents/{id}` | Get document details |
| DELETE | `/api/v1/documents/{id}` | Delete a document |
| GET | `/api/v1/documents/{id}/status` | Get processing status |

### Retrieval and Chat

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/query` | Ask a document question |
| POST | `/api/v1/search` | Search authorized documents |
| GET | `/api/v1/conversations` | List conversations |
| GET | `/api/v1/conversations/{id}` | Retrieve conversation history |

### Health and Monitoring

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/ready` | Readiness check |

All protected endpoints require authentication and appropriate authorization.

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.11+
- Node.js 20+
- PostgreSQL
- pgvector extension
- Ollama (if using a local LLM)
- Git
- Docker (recommended)

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd production-rag
```

### 2. Configure the Backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -e ".[dev]"
```

### 3. Configure the Frontend

```bash
cd frontend
npm install
```

### 4. Configure Environment Variables

Create `.env` files using `.env.example` as a reference.

### 5. Start the Backend

```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Start the Frontend

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

API documentation:

```text
http://localhost:8000/docs
```

These commands describe the intended development workflow; they require the corresponding application modules and configuration to be implemented.

---

## Environment Configuration

Example backend `.env.example`:

```env
APP_ENV=development
APP_NAME=production-rag
API_PORT=8000

DATABASE_URL=

VECTOR_DATABASE_URL=

LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=

EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=

AUTH_SECRET=
JWT_SECRET=

DOCUMENT_STORAGE_PATH=./storage/documents

LOG_LEVEL=INFO
```

Never commit actual credentials, API keys, tokens, or production secrets to GitHub.

---

## Evaluation Framework

A production-oriented RAG system must be evaluated systematically.

### Retrieval Metrics

| Metric | Purpose |
|---|---|
| Precision@K | Measures relevant retrieved chunks |
| Recall@K | Measures coverage of relevant chunks |
| MRR | Measures ranking quality |
| NDCG@K | Measures ranked retrieval quality |

### Generation Metrics

| Metric | Purpose |
|---|---|
| Faithfulness | Measures grounding in retrieved evidence |
| Answer Relevance | Measures relevance to the question |
| Context Relevance | Measures usefulness of retrieved context |
| Citation Accuracy | Measures correctness of source references |

### Security Metrics

- Unauthorized retrieval rate.
- Cross-matter leakage rate.
- Authorization bypass success rate.
- Unauthorized context inclusion rate.

**Security acceptance target:** Zero unauthorized document chunks in retrieved results and LLM context across the defined authorization test suite.

Do not report performance benchmarks or accuracy scores until they have been measured against a documented evaluation dataset.

---

## Testing Strategy

The project follows a layered testing approach.

### Unit Testing

Test individual components:

- Document parsers.
- Chunking algorithms.
- Embedding services.
- Retrieval functions.
- Authorization policies.
- Citation generation.

### Integration Testing

Test complete workflows:

- Upload to vector indexing.
- Query to retrieval.
- Retrieval to answer generation.
- Authentication to authorization.
- Document deletion and index cleanup.

### Security Testing

Test:

- Cross-tenant access.
- Cross-matter leakage.
- Unauthorized document retrieval.
- ID manipulation.
- Prompt injection in uploaded documents.
- Malicious file uploads.
- Sensitive information exposure.

### Evaluation Testing

Run a fixed dataset of questions and expected evidence to detect regressions when changing embedding models, chunking strategies, retrieval parameters, or LLMs.

---

## Deployment Architecture

The intended production architecture separates the frontend, API, asynchronous ingestion workers, database, vector index, and document storage.

```mermaid
flowchart TD
    CLIENT[Client]
    PROXY[Reverse Proxy]
    FRONT[Frontend]
    API[Backend API]
    QUEUE[Task Queue]
    WORKER[Ingestion Workers]
    DB[(PostgreSQL)]
    VECTOR[(Vector Index)]
    STORAGE[(Object Storage)]
    MODEL[LLM Service]

    CLIENT --> PROXY
    PROXY --> FRONT
    PROXY --> API
    API --> DB
    API --> VECTOR
    API --> MODEL
    API --> QUEUE
    QUEUE --> WORKER
    WORKER --> STORAGE
    WORKER --> DB
    WORKER --> VECTOR
```

### Production Considerations

- HTTPS and secure reverse proxy configuration.
- Database backups and recovery procedures.
- Asynchronous document processing.
- Queue retry and dead-letter handling.
- Rate limiting and request timeouts.
- Structured logging and monitoring.
- Database connection pooling.
- Document storage lifecycle management.
- Model inference capacity planning.
- Deployment and rollback procedures.

---

## Development Roadmap

### Phase 1 — Foundation
- [ ] Project architecture.
- [ ] Backend and frontend setup.
- [ ] Database schema.
- [ ] Authentication.
- [ ] Authorization model.

### Phase 2 — Document Ingestion
- [ ] Document upload.
- [ ] PDF parsing.
- [ ] Text extraction.
- [ ] Chunking.
- [ ] Embedding generation.
- [ ] Vector indexing.

### Phase 3 — Retrieval Engine
- [ ] Semantic search.
- [ ] Keyword search.
- [ ] Hybrid retrieval.
- [ ] Metadata filtering.
- [ ] Reranking.

### Phase 4 — Generation Engine
- [ ] LLM integration.
- [ ] Context construction.
- [ ] Prompt management.
- [ ] Citation generation.
- [ ] Unsupported-answer handling.

### Phase 5 — Privacy and Security
- [ ] Matter-level access control.
- [ ] Tenant isolation.
- [ ] Retrieval authorization.
- [ ] Leakage prevention tests.
- [ ] Prompt injection defenses.

### Phase 6 — Evaluation
- [ ] Evaluation dataset.
- [ ] Retrieval metrics.
- [ ] Generation metrics.
- [ ] Security evaluation.
- [ ] Regression testing.

### Phase 7 — Production Readiness
- [ ] Docker configuration.
- [ ] Background workers.
- [ ] Observability.
- [ ] Performance testing.
- [ ] Backup and recovery.
- [ ] Deployment documentation.

---

## Engineering Principles

This project follows these principles:

1. **Modular Architecture:** Keep ingestion, retrieval, generation, security, and evaluation independent.
2. **Separation of Concerns:** Separate business logic from API and UI layers.
3. **Security by Design:** Authorization must be part of the retrieval architecture.
4. **Evidence-Based Answers:** Generated answers should be traceable to retrieved sources.
5. **Configuration-Driven Design:** Models and retrieval parameters should be configurable.
6. **Testability:** Every critical component should be independently testable.
7. **Observability:** Track errors, latency, retrieval quality, and resource usage.
8. **Reproducibility:** Maintain fixed evaluation datasets and documented configurations.

---

## Project Status

**Development status:** Architecture and implementation roadmap.

Features listed in this README describe the intended system capabilities. They should be marked as implemented only after the corresponding functionality and tests exist.

---

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

## Author

**Kunal Yelgate**

GitHub: [Your GitHub Profile](https://github.com/kunal-yelgate)

---

*Building reliable, secure, and evidence-grounded document intelligence systems.*
