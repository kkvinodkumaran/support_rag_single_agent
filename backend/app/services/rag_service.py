from app.services.pdf_loader import load_pdf_text
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService
from app.utils.text_splitter import get_chunks

class RAGService:
    def __init__(self):
        self.vector = VectorStore()
        self.llm = LLMService()

    async def add_pdf(self, file):
        text = await load_pdf_text(file)
        chunks = get_chunks(text)
        if chunks:
            self.vector.add_chunks(chunks)
        return len(chunks)

    async def query(self, query: str, k: int):
        context_chunks = self.vector.search(query, k=k)
        context_blob = "\n".join(context_chunks) if context_chunks else "NO_CONTEXT"

        prompt = f"""
You are a customer support agent. Answer using ONLY the context.

Context:
{context_blob}

Question: {query}

Be concise, helpful, and factual.
"""
        answer = self.llm.generate(prompt)
        return answer, context_chunks
