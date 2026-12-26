# WiseFlow — Frontend and Transparency Requirements

## 1. Main screens
1. Workspace dashboard.
2. Upload flow.
3. Document overview and processing timeline.
4. Atomic element explorer.
5. Chunk explorer.
6. Chat and conversation history.
7. Retrieval inspector.
8. Citation/source viewer.
9. Evaluation dashboard.
10. Workspace and model settings.

## 2. Upload experience
Show:
- file name, size and detected type
- validation result
- upload progress
- processing job status
- current stage and timestamps
- warnings/errors
- retry option only where safe

Progress must come from persisted backend job events, not a simulated timer.

## 3. Document overview
Display:
- page count
- parser and processing version
- count of paragraphs/headings/lists/tables/images
- OCR page count
- chunk count
- embedding/index status
- warnings and processing duration

## 4. Element explorer
Allow filtering by page and element type. Show reading order, page number, heading parent, OCR provenance and linked assets. Tables should be rendered as tables, not only flattened text. Images should open through authorized asset routes.

## 5. Chunk explorer
Each chunk should show:
- chunk ID and ordinal
- heading path
- source page range
- token count
- element types
- source element links
- raw chunk text
- summary separately, if enabled
- embedding/index status and model version

Never imply a summary is original source text.

## 6. Retrieval inspector
Show:
- original query
- rewritten standalone query
- rewrite decision
- active document filters
- dense candidate rank/score
- MMR selection and configuration
- keyword candidate rank/score
- RRF rank/score and component ranks
- final context chunks
- citations and validation status

Scores from different retrievers are not directly comparable. Label them clearly.

## 7. Chat experience
- Display citations adjacent to supported answer content.
- Citation opens the exact authorized document version/page.
- Show an insufficient-evidence response clearly.
- Preserve follow-up context.
- Make selected document scope visible.
- Do not imply the response is legal advice.

## 8. Accessibility and reliability
Use keyboard-accessible controls, loading/empty/error states, pagination for large lists and responsive layouts. Never expose raw internal stack traces or storage paths.
