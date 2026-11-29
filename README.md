# DocuLens AI

![DocuLens AI cover featuring the attendance page of the sample PDF](assets/readme-cover.svg)

A PDF says **184 visits**. Does that mean 184 different people? In the sample reading-room report, the next paragraph explains that the same person may appear in the count more than once. DocuLens lets you check that context, jump to the original page, and keep the distinction in your notes.

[Try the sample](#try-the-reading-room-sample) · [Run locally](#run-locally) · [How answers are built](#how-answers-are-built) · [Privacy](#privacy-and-limits)

## Try the reading-room sample

1. Launch the app and choose **Open sample PDF**. It opens the original three-page [Northbank pilot report](sample_data/sample_document.pdf) and searches for `visits`.
2. Change the phrase to `184 visits`. **Find text** highlights the first occurrence on each matching page and counts all occurrences. Choose **View page** to inspect page 2, or switch to **Extracted text** to read its selectable text.
3. Choose **Save passage**, open **Notebook**, and add a note such as “Door counts include repeat visitors.” **Export notebook** downloads the passage, physical page number, document name, and your note as Markdown.

This walkthrough runs locally without an API key. The report is fictional and included so anyone can reproduce it.

![The live phrase search for 184 visits in the sample PDF](docs/screenshots/search.png)

## Run locally

Use Python 3.11. From the repository root on Windows, run these PowerShell commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

<details>
<summary>macOS or Linux</summary>

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

</details>

Open the localhost URL printed by Streamlit. To enable AI, copy `.env.example` to `.env`, set `OPENAI_API_KEY`, restart, and choose **Verify connection**. Then choose **Index document** or upload a PDF. The defaults are `gpt-4o-mini` for chat and `text-embedding-3-small` for embeddings. Use models available to your OpenAI account.

## Choose a workspace view

| View | What you can do | API usage |
| --- | --- | --- |
| **Find text** | Search words or literal phrases across extracted pages, inspect the first match per page, and save excerpts. Case and line breaks can vary. | Local |
| **Notebook** | Collect passages from search or chat evidence, add your own notes, revisit the source page, and export Markdown. | Local |
| **PDF preview** | Step through physical pages, switch between the rendered PDF and extracted text, and download the original. | Local |
| **Chat** | Ask a question or follow-up, inspect the three closest passages, open cited pages, and export the conversation with evidence. | OpenAI |
| **Overview** | Inspect file and processing details. Generate a document-wide summary, key points, concepts, study questions, FAQs, or conclusions. | Local details, OpenAI analysis |

<details>
<summary>See the workspace, notebook and original page</summary>

**Workspace**

![Welcome screen with upload and one-click sample actions](docs/screenshots/workspace.png)

**Reading notebook**

![A saved passage from page two with an editable reader note](docs/screenshots/notebook.png)

**PDF preview**

![Page two of the original report rendered in the app](docs/screenshots/preview.png)

</details>

## How answers are built

```mermaid
flowchart LR
    A[PDF] --> B[Validate and extract pages]
    B --> C[Local phrase search]
    C --> N[Reading notebook]
    B --> D[Overlapping chunks]
    D --> E[OpenAI embeddings]
    E --> F[Session Chroma collection]
    Q[Question or follow-up] --> F
    F --> G[Top three passages]
    G --> H[Relevance and quote checks]
    H --> I[Page-cited chat answer]
    I --> N
    D --> J[Whole-document batch analysis]
```

**Retrieval.** PyPDFLoader extracts text page by page. A recursive splitter targets 1,000 characters with 200 characters of overlap. OpenAI embeds the chunks and Chroma stores them in an ephemeral collection unique to the open document and session. A SHA-256 fingerprint prevents duplicate indexing.

**Citations.** For a follow-up, recent conversation helps form a standalone query. The answer model receives retrieved excerpts as factual evidence. The app checks each returned source ID and supporting quote, then supplies the physical page number from document metadata. The default relevance guard can return an insufficient-evidence response. Lower cosine distance means a closer vector match.

**Full-document work.** Overview actions read all extracted chunks in groups of six. A reduction step condenses source-backed notes while retaining their page references. The implementation and tradeoffs are in the [architecture notes](docs/architecture.md).

## Project map

```text
app.py                  Streamlit entry point
config/                 Model names, limits and environment validation
src/services/           PDF processing, retrieval, summaries, search and notebook export
src/ui/                 Chat, search, notebook, source explorer, overview and preview
src/prompts/            Grounding and relevance instructions
src/utils/              Session lifecycle, validation, logging and formatting
assets/                 Visual identity, illustrations and responsive styles
sample_data/            Original PDF and evaluation questions
tests/                  Unit, integration, OpenAI adapter and interface tests
docs/                   User guide, architecture and screenshots from the app
.github/workflows/      GitHub Actions checks
```

## Verification

```sh
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Tests exercise actual PDF extraction, splitting and ephemeral Chroma collections. Mocked OpenAI HTTP responses cover the production chat and embedding adapters without consuming API credit. Reading tests cover page numbering, literal phrase matching, notebook export and document replacement. To evaluate a configured model with the sample, use the [answerable and unanswerable questions](sample_data/evaluation.md).

## Privacy and limits

- Phrase search, page rendering and notebook editing run on the app host. A browser session holds one active PDF. Replacing or removing it clears its chat, saved passages, notes and index. Export anything you want to keep.
- Indexing sends document text to OpenAI. AI chat sends questions and retrieved excerpts. Follow-up reformulation uses recent conversation. Full-document analysis sends all extracted chunks in batches. These calls require network access and may incur charges.
- The default upload limit is 20 MiB, with ceilings of 500 pages and two million extracted characters. Unlock encrypted PDFs before upload. Scans need external OCR, and complex tables may lose their layout.
- Exact-quote validation checks where evidence came from. A model can still misinterpret it, and retrieval can miss a passage. Use the page viewer to inspect the original.
- The required LangChain Community dependency emits an upstream sunset warning. Optional OCR and layout-aware table extraction are candidates for future work.

On Windows with Python 3.11, all 33 automated tests passed. The browser walkthrough covered desktop, mobile and dark mode, including an actual notebook download. Live OpenAI generation and Docker execution were outside this verification run.

## Deployment and configuration

```sh
docker build -t doculens-ai .
docker run --rm --env-file .env -p 127.0.0.1:8501:8501 doculens-ai
```

For Streamlit Community Cloud, select `app.py` and Python 3.11, then configure `OPENAI_API_KEY` in the platform’s Secrets settings. Keep the key out of Git. Hosted access can consume the configured account’s quota.

The [user guide](docs/user_guide.md) covers environment settings, everyday actions, and troubleshooting. The project uses the [MIT License](LICENSE).
