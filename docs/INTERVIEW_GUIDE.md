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
