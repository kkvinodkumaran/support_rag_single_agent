# Backend — Customer Support RAG (FastAPI + LangChain)

### Run (uv)
```bash
uv sync
GROQ_API_KEY=xxx uv run uvicorn app.main:app --reload
```

### Endpoints
- `POST /upload` — multipart PDF upload → chunks indexed
- `POST /query` — JSON {query, k} → {answer, context[]}
- `GET /health` — health check
