# Using DocuLens AI

1. Launch Streamlit and open the local URL. Use **Upload your first PDF**, **New document** or the sidebar drop area. Choose **Open sample PDF** to load the three-page reading-room report directly into Find text.
2. Select **PDF preview** to read the original pages. Enter a physical page number or use Previous and Next. Choose Extracted text to read a selectable text version. If rendering fails, download the original file. **Overview** shows local extraction statistics.
3. Configure a key in `.env`, restart the app, and choose **Verify connection**. OpenAI must recognize both models. Choose **Index document** for an already-open PDF. Uploads made after verification start indexing immediately.
4. Ask a question in **Chat**. Inspect the answer's inline page citations, expand **Supporting evidence**, or open a passage in the source explorer. **View page** opens that precise page. The source explorer describes the latest answer. Earlier answers keep their own sources.
5. For full-document work, use **Overview → Document analysis** and choose an action. Each action reads all extracted chunks and places its result in Chat. A general chat question uses the three retrieved passages. The suggested summary button uses the full-document workflow.
6. To copy a response, expand **Copy response** and use the copy icon on the text block. **Export chat** downloads Markdown with the retained conversation and its supporting passages.
7. **Clear conversation** starts a fresh conversation with the same index. **Remove document** clears the file, collection and conversation. Replacing a document also resets the conversation. A duplicate upload leaves the active document in place.

## Search and reading notes

**Find text** searches the extracted text locally. Phrases ignore case and accommodate whitespace such as a line break. Results display the first match per page and the number of occurrences. More than six matching pages are grouped for navigation. The current query is retained when you visit another view.

**Save passage** appears in search results and chat source cards. In **Notebook**, edit the note under a saved passage and leave the field to apply the edit. Open its original page, remove the passage, or export the notebook as Markdown. Identical passages from the same page appear once. Clearing the chat keeps your notebook. Removing or replacing the PDF clears its notebook. Export it before ending the session.

## Environment settings

| Setting | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | Empty | Server-side OpenAI credential |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model with tool-calling support |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model used for the index and query |
| `MAX_FILE_SIZE_MB` | 20 | Maximum upload in MiB, from 1 through 200 |
| `OPENAI_TIMEOUT_SECONDS` | 45 | Timeout per attempt, from 1 through 300 seconds |
| `VERIFY_RELEVANCE` | true | Require a separate evidence check before chat generation |
| `CHUNK_SIZE`, `CHUNK_OVERLAP`, `TOP_K` | 1000, 200, 3 | Fixed retrieval configuration |
| `LOG_LEVEL` | INFO | Application logger level |

Restart after editing the environment file.

## Preferences

Expand **Workspace settings** to show or hide the source explorer and inspect the active model and retrieval settings. For appearance, open Streamlit's three-dot menu, choose **Settings**, then choose the light, dark or system theme. On narrow screens the sidebar collapses and content panels stack.

## Common issues

| Message or symptom | Action |
| --- | --- |
| API key required | Copy the environment example, set a valid server-side key, restart, then verify the connection. |
| Rate or quota limit | Check the OpenAI project's credit and limits, then retry. |
| Connection or timeout error | Check connectivity and retry. Failed indexing can be restarted on the same document. |
| Encrypted or unreadable PDF | Export an unlocked, valid PDF from its original source. |
| No extractable text | Run OCR locally, save a searchable PDF and upload that file. |
| Insufficient evidence | Ask a narrower question or inspect the source pages. Use Overview for a whole-document summary. |
| Unverifiable citation | Rephrase the question and retry. The app discarded the unverified answer. |
