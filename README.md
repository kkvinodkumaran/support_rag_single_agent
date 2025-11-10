# Support RAG Single Agent
*A Single‑Agent Customer Support RAG System built with FastAPI · LangChain · Groq · Chroma · Streamlit · uv · Docker*

---

- **Use case:** Upload a product PDF (manual/KB) and ask support questions; the app answers using **RAG** (retrieval‑augmented generation).
- **Stack:** FastAPI (API) · Streamlit (UI) · ChromaDB (vector store) · HuggingFace embeddings · Groq LLM (Llama family) · LangChain.
- **Run:** `docker compose up --build` → UI at **http://localhost:8501**, API docs at **http://localhost:8000/docs**.

---

## 1) Problem We’re Solving
Support teams handle long PDFs, repetitive questions, and slow lookups. This increases resolution time and inconsistency in answers.

**Goal:** Let users upload their support documents once, then **query them in natural language** and get accurate answers that cite the most relevant snippets.

**Benefits**
- Faster resolution with **context‑aware answers**.
- Reduces L1 load through self‑serve support.
- Consistent answers derived **only** from your documents.

---

## 2) High‑Level Solution
We implement a **single‑agent RAG pipeline**:

1. **Upload PDF** → extract text
2. **Chunk** the text for dense retrieval (LangChain splitters)
3. **Embed** chunks (HuggingFace MiniLM)
4. **Index** into **ChromaDB**
5. **Ask question** → **retrieve** top‑k chunks
6. **Groq LLM** generates the final answer **using retrieved context only**

No multi‑agent orchestration required—one agent handles **index + retrieve + answer**.

---

## 3) Architecture Overview

```
┌──────────────────────┐         ┌───────────────────────────────────────────┐
│  Streamlit UI        │  HTTP   │  FastAPI Backend                         │
│  - Upload PDF        ├────────▶│  /upload → PDF→Text→Chunks→Embed→Chroma  │
│  - Ask Question      │         │  /query  → Retrieve→LLM (Groq)→Answer    │
└─────────┬────────────┘         └───────────────┬──────────────────────────┘
          │                                      │
          │                                      ▼
          │                           ┌─────────────────────┐
          │                           │  ChromaDB (Vector)  │
          │                           │  + Embeddings       │
          │                           └─────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     Final Answer (Context + LLM)                            │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Components**
- **UI:** Streamlit `streamlit_app.py`
- **API:** FastAPI (`/upload`, `/query`)
- **RAG:** LangChain splitters + HuggingFace embeddings + ChromaDB
- **LLM:** Groq (default: `llama-3.1-8b-instant`)

---

## 4) Repository Layout

```
support_rag_single_agent/
├─ backend/
│  ├─ app/
│  │  ├─ main.py                # FastAPI app entry
│  │  ├─ router.py              # /upload, /query endpoints
│  │  ├─ models.py              # Pydantic request/response models
│  │  ├─ services/
│  │  │  ├─ rag_service.py      # Orchestrates PDF→chunks→index and RAG query
│  │  │  ├─ llm_service.py      # Groq client wrapper
│  │  │  ├─ vector_store.py     # Chroma + embeddings
│  │  │  └─ pdf_loader.py       # PyPDF2 text extraction
│  │  └─ utils/
│  │     └─ text_splitter.py    # LangChain text splitter config
│  ├─ pyproject.toml            # uv dependencies for backend
│  └─ Dockerfile                # backend container
├─ ui/
│  ├─ streamlit_app.py          # Upload + Ask tabs
│  ├─ api_client.py             # Calls backend
│  ├─ pyproject.toml            # uv dependencies for UI
│  └─ Dockerfile                # UI container
├─ docker-compose.yml           # one-command local run
├─ .env.example                 # sample env
└─ README.md                    # this file (or copy)
```

---

## 5) Environment & Configuration

Create a `.env` in the **project root** (same folder as `docker-compose.yml`):

```env
GROQ_API_KEY=gsk_...
MODEL_NAME=llama-3.1-8b-instant
```

**Notes**
- **Get Groq key:** Sign up at https://console.groq.com → create API key → paste as `GROQ_API_KEY`.
- **Model options (commonly available):**
  - `llama-3.1-8b-instant` (fast, cheap, good for RAG)
  - `llama-3.3-70b-versatile` (larger model, better quality, higher cost/latency)

> If you run without Docker, ensure the backend sees your env vars (e.g., `GROQ_API_KEY=... uv run uvicorn ...`).

---

## 6) How to Run

### A) Run Everything with Docker Compose (recommended)
From repository root:
```bash
docker compose up --build
```
Open:
- UI → http://localhost:8501
- API docs → http://localhost:8000/docs

### B) Run Locally with uv (no Docker)

**Backend**
```bash
cd backend
uv sync
GROQ_API_KEY=xxxx uv run uvicorn app.main:app --reload
# API at http://localhost:8000, docs at /docs
```

**UI**
```bash
cd ui
uv sync
BACKEND_HOST=localhost BACKEND_PORT=8000 uv run streamlit run streamlit_app.py
# UI at http://localhost:8501
```

---

## 7) API Contract

### `POST /upload` — Upload a PDF
- **Request:** multipart form, field name: `file`
- **Response:**
```json
{
  "message": "Indexed successfully",
  "chunks_indexed": 42
}
```

### `POST /query` — Ask a question
- **Request:**
```json
{
  "query": "How to reset the device?",
  "k": 5
}
```
- **Response:**
```json
{
  "answer": "To reset ...",
  "context": [
    "Snippet 1 ...",
    "Snippet 2 ..."
  ]
}
```

### `GET /health`
```json
{ "status": "ok" }
```

---

## 8) Technical Details

### 8.1 PDF → Text
- **PyPDF2** extracts text page by page (robust for most manuals).
- You can swap in `pymupdf` for more complex layouts.

### 8.2 Chunking
- **LangChain’s `RecursiveCharacterTextSplitter`** with `chunk_size≈900`, `chunk_overlap≈150`.
- Tunable per document type. Overlap preserves context continuity.

### 8.3 Embeddings
- **HuggingFace:** `sentence-transformers/all-MiniLM-L6-v2` (fast, 384‑dim, good baseline).
- Upgrade path: `bge-small-en`, `all-mpnet-base-v2`, or domain‑specific models.

### 8.4 Vector Store
- **ChromaDB (local persistent)** stored at `./data/chroma` (mounted in Docker).
- Pros: simple, embedded, no external infra for local dev.
- Swap‑in options: Pinecone, Qdrant, Weaviate for managed scale.

### 8.5 Retrieval
- **Similarity search (k = 5 by default)** via LangChain over Chroma.
- You can add:
  - **MMR** (diversity), **hybrid (BM25+dense)**, **reranking** (Cohere/Rerank).

### 8.6 LLM (Groq)
- Default: `llama-3.1-8b-instant`—great balance of **cost/speed/quality** for support Q&A.
- **Prompting:** “Use ONLY the provided context” to reduce hallucinations.
- You can add **citations** by appending source snippets/IDs.

---

## 9) Using the App

1. Open the **UI** → Upload your PDF (e.g., a product manual).
2. After success: go to **Ask tab** → type a question.
3. The app:
   - Retrieves top‑k snippets
   - Calls Groq LLM with **context + question**
   - Returns a concise answer + the retrieved context

---

## 10) Troubleshooting

- **No answers / bad answers**
  - Ensure the PDF text is extracted (open `/upload` response shows `chunks_indexed > 0`).
  - Increase `k` in the UI to 7–10 for broader context.
  - Check model choice (`MODEL_NAME`); try a larger model for better synthesis.

- **Env var not found**
  - In Docker, ensure `.env` is at repo root.
  - Locally, prefix the command with env: `GROQ_API_KEY=... uv run ...`

- **Chroma permission issues**
  - On host, ensure `./data` is writeable.

---

## 11) Extending This Project

- 🔐 **Auth** (API keys, JWT, BasicAuth) for upload/query
- 📄 **Multi‑file library** + file management UI
- 🧠 **Citations** and **source linking**
- 🧪 **Eval suite** (faithfulness / context relevance)
- 🧵 **Chat history** with memory window
- 🔎 **Better retrieval** (hybrid search / rerankers)
- 🚀 **Cloud‑ready**: swap Chroma for managed vector DB

---

## 12) License & Credits
- Built with **FastAPI**, **Streamlit**, **LangChain**, **ChromaDB**, **HuggingFace**, **Groq**.
- Use freely for learning and internal demos. For production, add authentication, observability, and stricter retrieval controls.

---

## 13) Quick Commands

**Docker (one‑shot):**
```bash
docker compose up --build
```

**Local backend:**
```bash
cd backend
uv sync
GROQ_API_KEY=xxx uv run uvicorn app.main:app --reload
```

**Local UI:**
```bash
cd ui
uv sync
BACKEND_HOST=localhost BACKEND_PORT=8000 uv run streamlit run streamlit_app.py
```

**Health check:**
```
GET http://localhost:8000/health
```

**API docs:**
```
http://localhost:8000/docs
```

---

Happy building! 🚀
