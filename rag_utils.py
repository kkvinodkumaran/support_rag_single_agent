import os
from io import BytesIO
from typing import List, Tuple
from dotenv import load_dotenv
from pypdf import PdfReader

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.docstore.document import Document

from groq import Groq

load_dotenv()

class SupportRAG:
    """
    Single-agent RAG helper:
      - index_pdfs: parse, split, embed, and store in Chroma
      - answer: retrieve context and call Groq LLM with grounded prompt
    """
    def __init__(self, persist_dir: str = ".rag_store", embed_model: str = "sentence-transformers/all-MiniLM-L6-v2",
                 model_name: str = "llama-3.1-8b-instant", groq_api_key: str = ""):
        os.makedirs(persist_dir, exist_ok=True)
        self.persist_dir = persist_dir
        self.embed_model = embed_model
        self.model_name = model_name
        self.embeddings = HuggingFaceEmbeddings(model_name=self.embed_model)
        self.db = Chroma(
            collection_name="support_kb",
            embedding_function=self.embeddings,
            persist_directory=self.persist_dir
        )
        self.groq = Groq(api_key=groq_api_key) if groq_api_key else None

    # ---------- Ingestion ----------
    def _pdfs_to_docs(self, files: List[bytes], names: List[str]) -> List[Document]:
        docs: List[Document] = []
        for data, fname in zip(files, names):
            reader = PdfReader(BytesIO(data))
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    docs.append(Document(page_content=text, metadata={"source": fname, "page": i+1}))
        return docs

    def _split_docs(self, docs: List[Document]) -> List[Document]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=950,
            chunk_overlap=150,
            separators=["\n\n", "\n", " ", ""]
        )
        return splitter.split_documents(docs)

    def index_pdfs(self, files: List[bytes], names: List[str]) -> int:
        """
        Ingest multiple PDFs (bytes), split into chunks, add to Chroma, persist.
        Returns number of chunks indexed.
        """
        docs = self._pdfs_to_docs(files, names)
        if not docs:
            return 0
        chunks = self._split_docs(docs)
        if not chunks:
            return 0
        self.db.add_documents(chunks)
        self.db.persist()
        return len(chunks)

    # ---------- Retrieval + Generation ----------
    def _build_prompt(self, question: str, contexts: List[str]) -> str:
        ctx = "\n\n".join([f"- {c}" for c in contexts]) if contexts else "NO_CONTEXT"
        return f"""
You are a helpful customer support assistant. Answer ONLY using the provided context.
If the context is insufficient, say so and request more specific documents.

Question:
{question}

Context:
{ctx}

Return a concise answer and include a short bullet list of supporting snippets.
"""

    def answer(self, question: str, k: int = 6) -> Tuple[str, List[Document]]:
        retriever = self.db.as_retriever(search_kwargs={"k": k})
        docs = retriever.get_relevant_documents(question)
        contexts = [d.page_content for d in docs]
        prompt = self._build_prompt(question, contexts)

        if not self.groq:
            return "GROQ_API_KEY is missing; cannot call LLM.", docs

        resp = self.groq.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": "Ground every answer strictly on the given context."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )
        answer = resp.choices[0].message.content
        return answer, docs
