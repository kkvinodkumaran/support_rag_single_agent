from pydantic import BaseModel
from typing import List

class UploadResponse(BaseModel):
    message: str
    chunks_indexed: int

class QueryRequest(BaseModel):
    query: str
    k: int = 5

class QueryResponse(BaseModel):
    answer: str
    context: List[str]
