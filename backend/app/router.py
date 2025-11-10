from fastapi import APIRouter, UploadFile, File
from app.models import QueryRequest, QueryResponse, UploadResponse
from app.services.rag_service import RAGService

router = APIRouter()
rag = RAGService()

@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    count = await rag.add_pdf(file)
    return UploadResponse(message="Indexed successfully", chunks_indexed=count)

@router.post("/query", response_model=QueryResponse)
async def query_rag(req: QueryRequest):
    answer, ctx = await rag.query(req.query, req.k)
    return QueryResponse(answer=answer, context=ctx)
