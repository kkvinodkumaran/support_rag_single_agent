import io
from PyPDF2 import PdfReader

async def load_pdf_text(file):
    # file is UploadFile
    data = await file.read()
    reader = PdfReader(io.BytesIO(data))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text += page_text + "\n"
    return text
