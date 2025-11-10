import chromadb
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

class VectorStore:
    def __init__(self):
        # Persist to ./data/chroma so docker-compose can volume mount it
        self.embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.client = chromadb.PersistentClient(path="./data/chroma")
        self.collection = Chroma(
            collection_name="support_docs",
            embedding_function=self.embedding,
            client=self.client,
        )

    def add_chunks(self, chunks):
        # chunks is a list[str]
        self.collection.add_texts(chunks)

    def search(self, query, k=5):
        docs = self.collection.similarity_search(query, k=k)
        return [d.page_content for d in docs]
