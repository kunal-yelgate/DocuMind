# WiseFlow — Initial API Specification

All routes are under `/api/v1`. Exact request/response schemas should be defined with Pydantic and TypeScript types before UI integration.

| Method | Route | Purpose |
|---|---|---|
| POST | `/workspaces` | Create workspace |
| GET | `/workspaces` | List user's workspaces |
| POST | `/workspaces/{workspace_id}/documents` | Upload document |
| GET | `/documents/{document_id}` | Document overview |
| GET | `/documents/{document_id}/versions` | List versions |
| GET | `/documents/{document_id}/processing` | Processing timeline/status |
| GET | `/documents/{document_id}/elements` | Paginated elements |
| GET | `/documents/{document_id}/chunks` | Paginated chunks |
| GET | `/chunks/{chunk_id}` | Chunk details |
| GET | `/assets/{asset_id}` | Authorized asset access |
| POST | `/conversations` | Create conversation |
| GET | `/conversations/{conversation_id}` | Conversation and history |
| POST | `/conversations/{conversation_id}/messages` | Ask a question |
| GET | `/retrieval-runs/{run_id}` | Inspect retrieval trace |
| POST | `/evaluations/runs` | Start evaluation |
| GET | `/evaluations/runs/{run_id}` | Evaluation report |

## API rules
- Authentication required for private resources.
- Enforce workspace membership and object-level authorization on every request.
- Never trust workspace/document IDs supplied by the browser without access checks.
- Use pagination for elements, chunks, events and messages.
- Return stable error codes and safe user-facing messages.
- Use idempotency where upload/job creation may be retried.
- Do not expose filesystem paths, internal storage keys or secrets.
- Use background jobs for parsing, OCR and indexing.
- Chat response should include message ID, retrieval-run ID, answer text, validated citations and abstention status.
