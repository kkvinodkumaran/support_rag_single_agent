from langchain_text_splitters import RecursiveCharacterTextSplitter

def get_chunks(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )
    return splitter.split_text(text)
