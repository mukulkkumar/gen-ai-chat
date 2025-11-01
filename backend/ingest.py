import io
import uuid
from typing import List, Dict
from pypdf import PdfReader
from utils import chunk_text
import vectorstore

def extract_text_from_pdf_bytes(file_bytes: bytes) -> str:
    # PdfReader expects a file path or a file-like object with seek(), so wrap bytes in BytesIO
    reader = PdfReader(io.BytesIO(file_bytes))
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            # skip page
            texts.append("")
    return "\n\n".join(texts)

def process_pdf_upload(upload_file) -> Dict:
    """Given a Starlette UploadFile-like object, read and ingest into vectorstore."""
    data = upload_file.file.read()
    text = extract_text_from_pdf_bytes(data)
    chunks = chunk_text(text, chunk_size=1000, overlap=200)
    docs = []
    for i, c in enumerate(chunks):
        docs.append({
            "id": str(uuid.uuid4()),
            "text": c,
            "metadata": {"source": upload_file.filename, "chunk": i}
        })
    vectorstore.add_documents(docs)
    return {"ingested_chunks": len(docs), "source": upload_file.filename}
