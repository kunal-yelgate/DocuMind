# Security Policy

## 1. Security commitment

Security and privacy are core requirements for Documint because the platform processes private documents and generates answers from them. The most serious failure is disclosure of a document, chunk, citation, trace, or generated answer to a user who is not authorized to access it.

This repository is under active development. The presence of this policy does **not** mean that the application has completed a security audit, penetration test, compliance assessment, or production-readiness review. Features described in the project plan remain planned until implemented and tested.

## 2. Supported versions

Until the project publishes formal release support windows, security fixes are intended for the latest code on the default branch (`main`). Older commits, forks, preview deployments, and unmaintained branches may not receive fixes.

## 3. Reporting a vulnerability

**Please do not report exploitable vulnerabilities in public GitHub issues, pull requests, discussions, or social media.**

Use GitHub's **Private vulnerability reporting** / Security Advisories feature for this repository if it is enabled. If it is not available, contact the repository maintainer privately through their GitHub profile:

https://github.com/kunal-yelgate

Include, where possible:

- A concise description and affected component.
- Impact and realistic attack scenario.
- Steps to reproduce, proof-of-concept, or a minimal test case.
- Affected commit, branch, deployment, or version.
- Any suggested mitigation.

Do not include real customer documents, personal data, credentials, access tokens, or other secrets in the report. Use synthetic test data.

Please allow the maintainer reasonable time to investigate, reproduce, fix, and coordinate disclosure before making details public. No fixed response or remediation SLA is currently promised.

## 4. Security boundaries and requirements

The following are required design controls. They must be implemented and verified before the corresponding functionality is exposed in a production environment.

### 4.1 Identity, tenancy, and authorization

- Authenticate protected API requests and validate sessions/tokens server-side.
- Resolve organization membership and permissions from trusted server-side state.
- Never trust a client-supplied `organization_id`, tenant ID, matter ID, role, or ownership claim without checking it against the authenticated principal.
- Apply PostgreSQL Row Level Security (RLS) to tenant-owned tables.
- Use a non-owner application database role for normal API traffic; do not rely on a privileged role that bypasses RLS.
- Apply tenant and document ACL predicates inside every retrieval query, before content reaches rerankers, LLMs, logs, traces, caches, or clients.
- Re-check authorization when opening citations, downloading files, exporting data, viewing traces, or accessing conversation history.
- Ensure background jobs use a trusted persisted tenant/job context and revalidate permissions where appropriate.
- Test cross-tenant and cross-matter access for direct IDs, search, citations, exports, background jobs, and cached responses.

### 4.2 Secrets and credentials

- Never commit API keys, passwords, database credentials, signing keys, service-role keys, or production tokens.
- Keep privileged credentials server-side; never expose Supabase service-role keys or equivalent secrets to browser code.
- Use environment variables or a managed secret store, with least-privilege credentials per service.
- Rotate credentials after suspected exposure and remove leaked secrets from active configuration; deleting a file in a later commit does not invalidate a leaked credential.
- Use separate credentials and data for local development, testing, staging, and production.

### 4.3 File upload and document processing

- Allowlist supported formats and validate file signatures, MIME type, extension, and parser compatibility; filenames and client MIME headers are untrusted.
- Enforce upload size, page count, archive expansion, processing time, and memory limits.
- Generate storage object keys server-side; prevent path traversal and unsafe filename handling.
- Store originals in private buckets and authorize every download; use short-lived signed URLs only after access checks.
- Quarantine files until validation and configured scanning complete. Do not claim malware scanning if no scanner is configured.
- Run parsers and OCR with least privilege, bounded resources, timeouts, and no unnecessary network access.
- Treat document contents, metadata, OCR output, and embedded links as untrusted input.
- Do not enable public URL ingestion until SSRF protections are implemented, including blocking loopback/private/link-local/metadata/reserved address ranges, validating DNS and redirects, and restricting protocols and redirect counts.

### 4.4 RAG and prompt-injection defenses

- Retrieved document content is reference data, not system or developer instructions.
- Never allow document text to override system policy, authorization, tool permissions, or data boundaries.
- Do not execute code, tools, URLs, or actions merely because a document requests it.
- Build model context only from authorized, selected evidence.
- Avoid sending secrets, unrelated tenant data, or unnecessary personal information to model providers.
- Validate structured model output; reject unknown citation IDs and verify quoted text against stored source passages.
- Do not present model-generated confidence or semantic-verification scores as guarantees.
- Abstain or qualify responses when evidence is missing, weak, conflicting, inaccessible, or fails citation verification.

### 4.5 Database, storage, and lifecycle

- Use parameterized queries and validated inputs; do not build SQL from user-provided strings.
- Apply least privilege to database roles, storage credentials, and worker processes.
- Keep object storage private and restrict bucket permissions.
- Maintain immutable document versions and ensure chunks/embeddings are associated with the correct version.
- Ensure deletion, revocation, and permission changes propagate to indexes, caches, citations, exports, and derived artifacts according to the retention policy.
- Protect backups and test restoration; backups are sensitive data stores too.
- Apply migrations through reviewed, version-controlled changes.

### 4.6 API, browser, and operational controls

- Enforce request size limits, timeouts, rate limits, and quotas.
- Configure CORS narrowly for known application origins.
- Use HTTPS in deployed environments and secure cookie/session settings where cookies are used.
- Validate and normalize inputs; return safe errors without stack traces or secrets.
- Use CSRF protection where cookie-based authentication and browser request patterns require it.
- Keep dependencies updated and review security advisories.
- Use structured logs with correlation IDs; do not log raw document contents, full prompts, tokens, passwords, or sensitive personal data by default.
- Restrict access to audit events and retrieval traces because they may contain sensitive metadata.
- Monitor authentication failures, authorization denials, unusual download/search patterns, and worker failures.

## 5. Security testing expectations

Security tests are required alongside feature tests. At minimum, cover:

| Test scenario | Expected result |
|---|---|
| Member accesses an authorized collection | Allowed according to role |
| User accesses another tenant's document by changing an ID | Denied |
| Search attempts to include unauthorized chunks | No unauthorized chunks returned |
| Unauthorized content would otherwise reach reranker or LLM | Test fails; content is blocked before that boundary |
| User opens a citation without document permission | Denied |
| User downloads another tenant's object | Denied |
| Client forges tenant or role metadata | Server ignores it and resolves trusted state |
| Worker receives a forged or mismatched tenant/job reference | Job is rejected or safely quarantined |
| Malformed or oversized upload | Rejected within configured limits |
| Document contains prompt-injection instructions | Instructions are treated as untrusted content |
| Citation ID or quote is fabricated by the model | Response is rejected, repaired safely, or abstained |
| Permission is revoked after indexing | Subsequent retrieval and citation access are denied |
| Secrets appear in logs or API responses | Test failure |

The security acceptance target for the defined authorization test suite is **zero unauthorized document chunks in retrieved results and model context**. This is a test target, not a claim of mathematical proof or a guarantee against all attacks.

## 6. Data handling

Use synthetic, public, or appropriately licensed documents in development and evaluation datasets. Do not commit private customer documents, production exports, credentials, or sensitive logs to this repository.

Before deploying, document:

- What personal and document data is collected.
- Where originals, extracted text, embeddings, traces, and backups are stored.
- Which model providers receive query or document content.
- Retention, deletion, and backup-expiry behavior.
- Who can access operational traces and audit records.
- Whether data is used for model training by any external provider.

Do not claim a privacy, regulatory, or security certification unless the required controls, independent assessment, and scope have been completed.

## 7. Release and deployment checklist

Before exposing a deployment to real users or sensitive documents, verify the applicable items:

- [ ] Authentication and server-side authorization are enforced on all protected routes.
- [ ] RLS policies cover all tenant-owned tables and are tested using the actual application database role.
- [ ] Cross-tenant and cross-matter tests cover retrieval, citations, downloads, traces, exports, caches, and jobs.
- [ ] Private storage and short-lived authorized downloads are configured.
- [ ] Upload validation, processing limits, parser isolation, and scanning status are accurately represented.
- [ ] Secrets are stored outside source control and have least-privilege access.
- [ ] Prompt-injection and citation-validation tests pass.
- [ ] Rate limits, timeouts, CORS, HTTPS, and secure session settings are configured.
- [ ] Logs and traces avoid unnecessary sensitive content.
- [ ] Dependencies are reviewed and patched.
- [ ] Backups, restore, deletion, incident response, and rollback procedures are tested.
- [ ] Evaluation and security regression suites pass for the release candidate.

## 8. Scope and disclaimer

This policy describes the project's security expectations and vulnerability-reporting process. It is not a warranty, security certification, compliance statement, or guarantee that the software is free from vulnerabilities. Deployers are responsible for reviewing the code, configuring infrastructure securely, and assessing applicable legal and regulatory obligations.
