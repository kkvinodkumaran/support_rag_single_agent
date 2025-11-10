import streamlit as st
from api_client import upload_pdf, query_support

st.set_page_config(page_title="Support RAG — Single Agent", layout="wide")
st.title("📘 Customer Support — RAG System")

tab1, tab2 = st.tabs(["📄 Upload PDF", "💬 Support Agent"])

with tab1:
    st.header("Upload Knowledge Base (PDF)")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])
    if uploaded_file and st.button("Upload & Index"):
        with st.spinner("Indexing PDF…"):
            result = upload_pdf(uploaded_file)
        st.success(f"✅ Indexed {result['chunks_indexed']} chunks")

with tab2:
    st.header("Ask a Question")
    question = st.text_input("Enter your question")
    k = st.slider("Top‑k context", 1, 10, 5)
    if st.button("Ask"):
        with st.spinner("Generating response…"):
            res = query_support(question, k)
        st.subheader("✅ Answer")
        st.write(res["answer"])
        st.subheader("📌 Retrieved Context")
        for i, ctx in enumerate(res["context"], start=1):
            st.markdown(f"**{i}.** {ctx}")
