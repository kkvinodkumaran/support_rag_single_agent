import os
import io
from typing import List
import streamlit as st
from dotenv import load_dotenv

from rag_utils import SupportRAG

load_dotenv()

st.set_page_config(page_title="Support RAG (Single Agent)", page_icon="📞", layout="wide")
st.title("📞 Support RAG — Single Agent")
st.caption("Upload PDFs → Index → Ask Questions (RAG)")

rag = SupportRAG(
    persist_dir=os.getenv("PERSIST_DIR", ".rag_store"),
    embed_model=os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
    model_name=os.getenv("MODEL_NAME", "llama-3.1-8b-instant"),
    groq_api_key=os.getenv("GROQ_API_KEY", ""),
)

# Sidebar: Upload & Rebuild
st.sidebar.header("📄 Upload PDFs")
uploaded = st.sidebar.file_uploader("Upload one or more PDFs", type=["pdf"], accept_multiple_files=True)
rebuild = st.sidebar.button("Rebuild Index")

if uploaded and rebuild:
    with st.spinner("Indexing..."):
        pdf_bytes: List[bytes] = [io.BytesIO(f.read()) for f in uploaded]
        names = [f.name for f in uploaded]
        n_chunks = rag.index_pdfs(pdf_bytes, names)
        st.sidebar.success(f"Indexed {n_chunks} chunks from {len(uploaded)} file(s).")

# Main: Q&A
query = st.text_input("💬 Ask a question about your documents")
k = st.slider("Top‑k passages", 2, 12, 6, 1)
ask = st.button("Ask")

if ask and query.strip():
    with st.spinner("Retrieving & generating answer..."):
        ans, docs = rag.answer(query, k=k)
        st.subheader("🧾 Answer")
        st.write(ans or "No answer.")

        with st.expander("🔎 Retrieved Context"):
            for i, d in enumerate(docs, 1):
                src = d.metadata.get("source")
                page = d.metadata.get("page")
                st.markdown(f"**{i}. Source:** {src} — **Page:** {page}")
                st.write(d.page_content)
                st.markdown("---")
