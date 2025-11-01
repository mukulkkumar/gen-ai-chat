# Backend (FastAPI) for gen_ai_chat

## Prerequisites
- Python 3.9+
- (Recommended) Use a virtual environment:
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```

## Models Used

### Embedding Model (EMBED_MODEL)
- Default: `all-MiniLM-L6-v2` from Sentence Transformers
- Source: [sentence-transformers](https://www.sbert.net/) package
- Purpose: Converts text chunks into vector embeddings for similarity search
- Alternative models:
  - `paraphrase-MiniLM-L3-v2` (faster, smaller)
  - `multi-qa-mpnet-base-dot-v1` (more accurate but slower)
- Location: Downloaded automatically from Hugging Face Hub on first use
- Usage: Set `EMBED_MODEL` in .env to change

### LLM Model (LLM_MODEL)
- Default: `google/flan-t5-small` from Hugging Face
- Source: [transformers](https://huggingface.co/docs/transformers/index) package
- Purpose: Generates RAG answers from context and questions
- Alternative models:
  - `google/flan-t5-base` (better quality, larger)
  - `facebook/opt-125m` (fast but basic)
- Location: Downloaded from Hugging Face Hub
- Usage: Set `LLM_MODEL` in .env to change

## Environment Setup
1. Copy `.env.example` to `.env` and set variables:
```ini
CHROMA_DB_DIR=./chroma_db
EMBED_MODEL=all-MiniLM-L6-v2    # Sentence Transformers model
LLM_MODEL=google/flan-t5-small  # Hugging Face model
```
2. No OpenAI API key required (all models run locally).

## How to Run
```powershell
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints
- `POST /ingest` — Upload a PDF (form field `file`). Extracts text, chunks, embeds, and stores in ChromaDB.
- `POST /query` — JSON `{ "question": "..." }`. Retrieves relevant chunks, runs RAG answer using local LLM, returns answer and sources.

## Detailed Process / Flow
1. **PDF Ingestion**
	- User uploads a PDF via `/ingest`.
	- Backend extracts text from PDF, splits into overlapping chunks.
	- Each chunk is embedded using Sentence Transformers (local model).
	- Chunks and embeddings are stored in ChromaDB (vector database).
2. **Query / RAG Chat**
	- User sends a question to `/query`.
	- Backend embeds the question, searches ChromaDB for top relevant chunks.
	- Context is assembled from retrieved chunks (with source info).
	- A prompt is built and sent to a local LLM (default: Flan-T5-small) for answer generation.
	- The answer and source metadata are returned.

## Troubleshooting
- If you see ChromaDB migration errors, delete the `chroma_db` directory and restart the backend.
- If the LLM model is too large, set `LLM_MODEL` to a smaller Hugging Face model (e.g., google/flan-t5-small).
- If embeddings are slow, try a smaller `EMBED_MODEL`.

## Production Notes
- Add authentication, rate limiting, and background tasks for large PDFs.
- Use a persistent ChromaDB configuration for real deployments.

## Example .env
```
CHROMA_DB_DIR=./chroma_db
EMBED_MODEL=all-MiniLM-L6-v2
LLM_MODEL=google/flan-t5-small
PORT=8000
```
