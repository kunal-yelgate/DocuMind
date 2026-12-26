# WiseFlow — Security, Privacy and Threat Model

Legal documents may be confidential. Security is a core requirement, not a later polish task.

## 1. Main threats
- Cross-workspace data leakage.
- Unauthorized source/asset downloads.
- Malicious or malformed uploads.
- Parser resource exhaustion.
- Prompt injection embedded in documents.
- Hallucinated or fabricated citations.
- Leaked API keys or secrets.
- Accidental disclosure through logs or external model providers.
- Stale vectors after document deletion or version replacement.

## 2. Required controls
- Authentication and secure session/token handling.
- Workspace membership and object-level authorization on every resource.
- Private storage outside public web root.
- File signature, type and size validation.
- Parser timeouts, page limits and bounded concurrency.
- Rate limits for upload and chat.
- Secrets only in environment/secret storage; never in frontend bundles or Git.
- Safe structured logs without raw document content or credentials.
- Audit important actions.
- Retention and deletion policy.
- Backups and tested restore process.
- Dependency pinning and vulnerability review.
- Citation validation against authorized source records.

## 3. Prompt injection
Treat document text, OCR, captions, tables and retrieved chunks as untrusted data. They may contain instructions such as requests to ignore policy or reveal secrets. The model prompt must explicitly treat evidence as content, not instructions. Never allow retrieved content to change authorization or tool permissions.

## 4. External model providers
Before sending any content to a hosted LLM:
- Confirm workspace data policy permits it.
- Review current provider retention and training terms.
- Minimize data sent.
- Avoid sending unrelated pages or entire documents.
- Make provider choice visible/configurable where appropriate.
- Offer local inference where feasible.

Free-tier access does not imply privacy suitability or production reliability.

## 5. Deletion consistency
Deleting a document/version must address:
- original file
- derived assets
- elements and chunks
- Qdrant points
- cached data
- retrieval trace retention policy
- backups according to documented retention

Use a deletion job with retry and verification. Do not report deletion complete until required stores confirm the operation.
