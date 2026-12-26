# WiseFlow — Agent Context Pack

This directory is the working documentation source of truth for building WiseFlow in small, testable milestones.

## Read order
1. `PROJECT.md` — product definition, users, goals and non-goals.
2. `PLAN.md` — milestone roadmap and acceptance gates.
3. `IMPLEMENT.md` — mandatory coding-agent workflow and implementation rules.
4. `ARCHITECTURE.md` — system components, boundaries and deployment.
5. `PIPELINE.md` — ingestion, retrieval, generation and transparency flows.
6. `DATA_MODEL.md` — PostgreSQL entities, relationships and Qdrant payload.
7. `API_SPEC.md` — initial API contracts and authorization expectations.
8. `EVALUATION.md` — datasets, metrics, experiments and release gates.
9. `SECURITY.md` — privacy, tenant isolation, file safety and prompt injection.
10. `TECH_STACK.md` — tools, model strategy and zero-cost constraints.
11. `UI_UX.md` — screens and transparency requirements.
12. `INTERVIEW_GUIDE.md` — how to explain the system accurately.

## Source-of-truth rules
- `PROJECT.md` owns product scope.
- `ARCHITECTURE.md` owns system boundaries and major design.
- `PIPELINE.md` owns data-processing and query flows.
- `DATA_MODEL.md` owns persistence concepts.
- `PLAN.md` owns phase order and acceptance criteria.
- `IMPLEMENT.md` owns agent behavior.
- If two documents conflict, stop and report the conflict; do not silently choose.
- Record significant changes in `decisions/` as Architecture Decision Records (ADRs).

## How to start
Give the coding agent `AGENTS.md` plus this folder. Ask it to perform **Phase 0 only** from `PLAN.md`. It must inspect the existing repository before editing and must not generate the entire application in one pass.

## Project maturity labels
Every feature must be labelled as one of:
- `PLANNED`
- `IN_PROGRESS`
- `IMPLEMENTED`
- `TESTED`
- `BENCHMARKED`

Do not call a feature production-ready merely because code exists.
