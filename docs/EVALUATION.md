# WiseFlow — Evaluation and Quality Strategy

Evaluation is a core feature. Do not add advanced retrieval techniques and then claim improvement without a repeatable comparison.

## 1. Gold dataset
Start with 30–50 manually reviewed cases from public-domain, synthetic or appropriately licensed documents. Expand toward 100+.

Each case should include:
- case ID and dataset version
- document/version scope
- question
- expected answer points
- expected evidence chunk/page IDs
- answerability label (`answerable`, `unanswerable`, `conflicting`)
- type (`exact lookup`, `table lookup`, `comparison`, `multi-hop`, `follow-up`, `unanswerable`, `conflict`)

Do not send confidential documents to third-party evaluators without authorization.

## 2. Metrics
| Stage | Metrics |
|---|---|
| Parsing | page coverage, extraction completeness |
| OCR | character error rate, word error rate |
| Tables | cell/row/column preservation |
| Query rewrite | intent preservation, entity/constraint preservation |
| Retrieval | Recall@K, Precision@K, MRR, nDCG@K |
| MMR | relevance and redundancy/diversity review |
| RRF | ranking metrics against gold evidence |
| Generation | faithfulness, correctness, completeness |
| Citations | citation precision, citation coverage/recall |
| Abstention | correct abstention, unsupported answer rate |
| System | latency, memory, error rate, provider usage/cost |

Automated LLM judges are supplementary, not ground truth. Maintain human-reviewed examples, especially for legal content.

## 3. Required experiments
1. Fixed-size vs heading-aware chunking.
2. Raw text vs table-aware representation.
3. Summaries on vs off.
4. Dense-only vs keyword-only vs hybrid.
5. Dense vs dense+MMR.
6. RRF vs no fusion.
7. MMR-before-RRF vs RRF-before-final-MMR.
8. Original query vs history-aware rewrite.
9. Chunk sizes and overlap values.
10. Embedding model alternatives.
11. Optional reranker only if a measured failure justifies it.

Change one major variable at a time. Save dataset version, code/config version, model versions, metrics and representative failures.

## 4. Initial targets — not achieved claims
- Every indexed chunk has source version and page/element provenance where available.
- No cross-workspace retrieval in authorization tests.
- Every answer citation resolves to an authorized source.
- Retrieval Recall@10 target >= 0.85 on the reviewed initial dataset.
- Citation precision target >= 0.95 on reviewed answer cases.
- Unanswerable cases abstain rather than invent evidence.
- Evaluation runs are reproducible.

These are targets only. Report measured values and dataset size honestly.

## 5. Release gates
Do not call retrieval ready until it beats or meets a recorded baseline. Do not call answer generation grounded until citation and abstention tests pass. Do not call the system production-ready until security, recovery, deletion and operational tests pass.
