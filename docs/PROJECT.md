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
