from fastapi import FastAPI
from app.router import router

app = FastAPI(title="Customer Support RAG (Single Agent)")
app.include_router(router)

@app.get("/health")
def health():
    return {"status": "ok"}
