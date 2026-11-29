<div align="center">

<img src="assets/readme-cover.svg" alt="DocuLens AI cover featuring the attendance page of the sample PDF" width="100%"/>

# 🔎 DocuLens AI — Cited PDF Intelligence & Reading Workspace

### Grounded RAG Q&A · Exact-Quote Verification · Local Phrase Search · Reading Notebook · Map-Reduce Summarization

<p>
  <a href="https://doculens-ai-rag.streamlit.app/">
    <img src="https://img.shields.io/badge/Live_Demo-Streamlit_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
  </a>
  <img src="https://img.shields.io/badge/Python-3.11-1E293B?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/Streamlit-1.67-1E293B?style=for-the-badge&logo=streamlit"/>
  <img src="https://img.shields.io/badge/LangChain-RAG_Pipeline-1E293B?style=for-the-badge&logo=langchain"/>
  <img src="https://img.shields.io/badge/OpenAI-GPT--4o--mini-10A37F?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/ChromaDB-Vector_Store-1E293B?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Pytest-33_Passing-15803D?style=for-the-badge&logo=pytest"/>
  <img src="https://img.shields.io/badge/Ruff-Checked-1E293B?style=for-the-badge&logo=ruff"/>
  <img src="https://img.shields.io/badge/License-MIT-4F46E5?style=for-the-badge"/>
</p>

<p>
  👉 <a href="https://doculens-ai-rag.streamlit.app/"><strong>Launch Live App on Streamlit Cloud (doculens-ai-rag.streamlit.app)</strong></a>
</p>

<p>
  <a href="#-try-the-reading-room-sample">Try the Sample</a> ·
  <a href="#-languages-models--tech-stack">Languages &amp; Models</a> ·
  <a href="#-workspace-showcase">Workspace Showcase</a> ·
  <a href="#-how-answers-are-built">How Answers Are Built</a> ·
  <a href="#-run-locally">Run Locally</a> ·
  <a href="#-privacy-and-limits">Privacy &amp; Limits</a>
</p>

</div>

---

A PDF says **184 visits**. Does that mean 184 different people? In the sample reading-room report, the next paragraph explains that the same person may appear in the count more than once. **DocuLens AI** lets you verify every answer against exact extracted quotes, jump straight to the physical PDF page, and capture reading notes without losing provenance.

---

## 🧠 Languages, Models & Tech Stack

| Layer | Technologies & Models Used | Purpose in DocuLens AI |
|---|---|---|
| **Programming Languages** | **Python 3.11**, **CSS3**, **HTML5 / SVG**, **Dockerfile / YAML** | Application services, RAG orchestration, responsive light/dark styling, vector illustrations & CI/CD |
| **Chat & Reasoning LLM** | **OpenAI `gpt-4o-mini`** *(default, configurable via `OPENAI_MODEL`)* | Structured-output Q&A (`function_calling` + Pydantic `Draft`/`Block`/`Evidence`), follow-up query rewriting, relevance guardrails & batch map-reduce synthesis |
| **Embedding Model** | **OpenAI `text-embedding-3-small`** *(default, configurable via `OPENAI_EMBEDDING_MODEL`)* | Dense semantic chunk embeddings for cosine similarity retrieval |
| **Vector Database** | **ChromaDB `1.5.9`** (`langchain-chroma`) | Ephemeral, SHA-256 deduplicated per-document/per-session vector collections (`top_k = 3`) |
| **Orchestration & Validation** | **LangChain** (`1.5.2`), **Pydantic v2** | Recursive character splitting (`1,000` chars / `200` overlap), prompt templates & strict citation schema enforcement |
| **PDF & Rendering Engines** | **PyPDF `7.2.0`** (`PyPDFLoader`), **PyPDFium2 `5.15.2`** | Page-preserving text extraction and crisp physical page image previews |
| **Frontend Framework** | **Streamlit `1.67.0`** | 5-view interactive workspace with custom Indigo-Slate light/dark theming |
| **Quality & Testing** | **Pytest `9.2.0`** (`33/33` tests), **Ruff `0.17.6`**, **GitHub Actions** | Unit, security, citation-guard, OpenAI adapter, UI & reading-lifecycle verification |

---

## 🎯 Try the Reading-Room Sample (No API Key Needed)

1. Launch the app and choose **Open sample PDF**. It opens the original three-page [Northbank pilot report](sample_data/sample_document.pdf) and searches for `visits`.
2. Change the phrase to `184 visits`. **Find text** highlights the first occurrence on each matching page and counts all occurrences. Choose **View page** to inspect page 2, or switch to **Extracted text** to read selectable text.
3. Choose **Save passage**, open **Notebook**, and add a note such as *"Door counts include repeat visitors."* **Export notebook** downloads the passage, physical page number, document name, and your note as Markdown.

---

## 📸 Workspace Showcase

<table>
<tr>
<td width="50%" align="center">
  <img src="docs/screenshots/workspace.png" alt="Welcome screen with upload and one-click sample actions" width="100%"/>
  <br/><sub><b>Workspace Home</b> — Upload any text PDF (up to 20 MiB) or launch the built-in sample</sub>
</td>
<td width="50%" align="center">
  <img src="docs/screenshots/search.png" alt="Live phrase search for 184 visits in the sample PDF" width="100%"/>
  <br/><sub><b>Find Text</b> — Literal phrase search with match counts, highlighting &amp; page jump</sub>
</td>
</tr>
<tr>
<td width="50%" align="center">
  <img src="docs/screenshots/notebook.png" alt="Reading notebook with saved passage and reader note" width="100%"/>
  <br/><sub><b>Reading Notebook</b> — Curate cited passages with personal notes &amp; Markdown export</sub>
</td>
<td width="50%" align="center">
  <img src="docs/screenshots/preview.png" alt="PDF preview rendering page two of the report" width="100%"/>
  <br/><sub><b>PDF Preview</b> — Step through rendered physical pages or inspect extracted page text</sub>
</td>
</tr>
</table>

---

## 🧭 Five Integrated Workspace Views

| View | What You Can Do | Execution / API |
|---|---|---|
| **Chat** | Ask a question or follow-up, inspect the top 3 retrieved passages in the **Source explorer**, jump to cited pages, and export conversation + evidence as Markdown. | OpenAI (`gpt-4o-mini` + `text-embedding-3-small`) |
| **Find text** | Search words or exact phrases across extracted pages, inspect matches per page, and save excerpts straight to your Notebook. | 100% Local |
| **Notebook** | Collect passages from search or chat evidence, edit notes, revisit the physical source page, and download a Markdown study sheet. | 100% Local |
| **PDF preview** | Step through rendered physical PDF pages (`PyPDFium2`), switch to extracted text, and download the original document. | 100% Local |
| **Overview** | Inspect file metadata, chunk count & SHA-256 status; generate document-wide summaries, key points, concepts, study questions, FAQs, or conclusions. | Local metadata + OpenAI map-reduce |

---

## 🔄 How Answers Are Built

```mermaid
flowchart LR
    A[PDF Upload] --> B[Validate & Extract Pages<br/>PyPDF + Limits]
    B --> C[Local Phrase Search]
    C --> N[Reading Notebook]
    B --> D[Recursive Chunks<br/>1000 chars · 200 overlap]
    D --> E[OpenAI Embeddings<br/>text-embedding-3-small]
    E --> F[Session ChromaDB Collection<br/>SHA-256 Deduplicated]
    Q[Question / Follow-up] --> R[Query Rewrite<br/>gpt-4o-mini]
    R --> F
    F --> G[Top 3 Passages]
    G --> H[Relevance Guard &<br/>Exact-Quote Validation]
    H --> I[Page-Cited Answer]
    I --> N
    D --> J[Batch Map-Reduce Analysis<br/>6-Chunk Groups]
```

- **Retrieval:** `PyPDFLoader` extracts text page by page. A recursive character splitter targets `1,000` characters with `200` characters of overlap. OpenAI `text-embedding-3-small` embeds the chunks and `ChromaDB` stores them in an ephemeral per-session collection keyed by SHA-256 document fingerprint.
- **Fail-Closed Citations:** For follow-ups, the last 3 conversation turns help form a standalone query. A relevance guard verifies evidence exists before drafting; every answer block requires verified `source_id` + verbatim `quote` substrings present in retrieved context, and only the application injects `[Page N]` markers.
- **Whole-Document Analysis:** Overview actions map across every chunk in batches of 6 and iteratively condense source-backed notes in batches of 12 without losing page provenance. See [architecture notes](docs/architecture.md) for tradeoffs.

---

## 🛠️ Run Locally

Use **Python 3.11**. From the repository root on Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

<details>
<summary><b>macOS or Linux setup</b></summary>

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

</details>

To enable AI Chat & Overview analysis, copy `.env.example` to `.env`, set `OPENAI_API_KEY`, restart, and click **Verify connection** in the sidebar.

---

## 📁 Project Map

```text
DocuLens-AI/
├── app.py                  # Streamlit workspace entry point (5 integrated views)
├── config/settings.py      # Validated model names, chunk limits & environment config
├── src/
│   ├── prompts/            # Grounding, query-rewrite & relevance-guard prompts
│   ├── services/           # PDF loader, text splitter, Chroma store, RAG engine, summarizer & notebook
│   ├── ui/                 # Chat, Find text, Notebook, Source explorer, Overview & PDF preview
│   └── utils/              # Session lifecycle, input validation, logging & formatting
├── assets/                 # Visual identity, SVG illustrations & responsive light/dark CSS
├── sample_data/            # Northbank pilot report PDF & evaluation questions
├── tests/                  # 33 unit, citation-guard, security, OpenAI adapter & UI tests
├── docs/                   # User guide, architecture notes & UI screenshots
├── Dockerfile              # Containerized Streamlit runtime
└── .github/workflows/ci.yml
```

---

## ✅ Verification & Testing

```sh
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

All **33 automated tests** pass (`pytest`), covering actual PDF extraction, recursive splitting, ephemeral Chroma collections, fail-closed citation guards, mocked OpenAI chat/embedding adapters, literal phrase search, notebook export, and security/limit checks. Evaluate any configured model using [evaluation questions](sample_data/evaluation.md).

---

## 🔒 Privacy, Limits & Deployment

- **Local vs. API Scope:** Phrase search, PDF page rendering, and notebook editing run locally on the app host. Indexing, AI chat, and Overview analysis send extracted chunks/queries to OpenAI and may incur API charges.
- **Upload Ceilings:** Default `20 MiB` upload limit, `500` pages max, and `2,000,000` extracted characters max (configurable `MAX_FILE_SIZE_MB` up to `200`). Encrypted PDFs and image-only scans without selectable text are rejected cleanly.
- **Docker:**
  ```sh
  docker build -t doculens-ai .
  docker run --rm --env-file .env -p 127.0.0.1:8501:8501 doculens-ai
  ```
- **Streamlit Community Cloud (Live):** Deployed at [doculens-ai-rag.streamlit.app](https://doculens-ai-rag.streamlit.app/) (`app.py`, Python 3.11). Configure `OPENAI_API_KEY` in Secrets to enable AI Chat & Overview analysis (the sample walkthrough, Find Text, PDF Preview, and Notebook work without an API key).

---

## 👨‍💻 Author & License

**Aditya Kumar** — 2026 B.Tech AI & Data Science Graduate  
- **GitHub:** [@adityasingh300](https://github.com/adityasingh300) · **Portfolio:** [aditya-kumar-portfolios.netlify.app](https://aditya-kumar-portfolios.netlify.app/) · **LinkedIn:** [aditya-kumar6](https://www.linkedin.com/in/aditya-kumar6/)
- Detailed usage & troubleshooting: [User Guide](docs/user_guide.md) · Architecture: [Architecture Notes](docs/architecture.md)
- Licensed under the [MIT License](LICENSE).
