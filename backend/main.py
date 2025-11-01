import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import pipeline
from dotenv import load_dotenv

from ingest import process_pdf_upload
from vectorstore import query_collection

load_dotenv()


# Local LLM model for RAG answers (use a smaller default model to reduce memory/disk use)
LLM_MODEL = os.getenv("LLM_MODEL", "google/flan-t5-small")
_llm_pipe = None

app = FastAPI(title="gen_ai_chat backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


@app.post("/ingest")
async def ingest_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    result = process_pdf_upload(file)
    return {"status": "ok", "result": result}


@app.post("/query")
async def query(req: QueryRequest):
    # Step 1: retrieve top contexts from vectorstore
    results = query_collection(req.question, n_results=4)
    documents = []
    # results dict shape: keys 'documents','metadatas','ids'
    docs = results.get('documents', [])
    metas = results.get('metadatas', [])
    for idx, dset in enumerate(docs):
        # dset is a list of docs for query i (we did one query)
        for i, doc in enumerate(dset):
            md = metas[idx][i] if idx < len(metas) and i < len(metas[idx]) else {}
            documents.append({"text": doc, "metadata": md})

    # Step 2: build prompt
    context_text = "\n---\n".join([f"Source: {d['metadata'].get('source','?')}\n{d['text']}" for d in documents])
    system_prompt = "You are an assistant that answers questions using the provided context from documents. If the answer is not in the context, say you don't know. Cite the source filename when possible."
    user_prompt = f"Context:\n{context_text}\n\nQuestion: {req.question}\nAnswer concisely and include source references."

    # Call local Hugging Face LLM for answer
    global _llm_pipe
    if _llm_pipe is None:
        try:
            # Use text2text pipeline which works well with instruction-tuned encoder-decoder models like Flan-T5
            _llm_pipe = pipeline("text2text-generation", model=LLM_MODEL, max_new_tokens=256)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load LLM model: {e}")
    prompt = f"{system_prompt}\n\n{user_prompt}"
    try:
        result = _llm_pipe(prompt)
        # text2text and text-generation pipelines both return generated_text
        answer = result[0].get("generated_text") if result and isinstance(result[0], dict) else str(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM inference error: {e}")

    return {"answer": answer, "sources": [d['metadata'] for d in documents]}
