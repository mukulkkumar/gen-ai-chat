import os
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

CHROMA_DIR = os.getenv("CHROMA_DB_DIR", "./chroma_db")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
_st_model = None
_chroma_client = None

def get_chroma_client():
    """Create and cache a single Chroma client per process."""
    global _chroma_client
    if _chroma_client is not None:
        return _chroma_client
    settings = Settings(chroma_db_impl="duckdb+parquet", persist_directory=CHROMA_DIR)
    try:
        _chroma_client = chromadb.Client(settings=settings)
    except TypeError:
        try:
            _chroma_client = chromadb.Client(settings)
        except Exception:
            _chroma_client = chromadb.Client()
    except ValueError as e:
        msg = str(e)
        if 'deprecated configuration' in msg or 'chroma-migrate' in msg or 'migrate' in msg:
            print('\n[ChromaDB migration required] ' + msg + '\n')
            print('If you do not need existing data, delete the directory: ' + CHROMA_DIR)
            print('Or install the migration tool and run: pip install chroma-migrate; chroma-migrate')
            print('Falling back to an in-memory Chroma client (no persistence).\n')
            _chroma_client = chromadb.Client()
        else:
            raise
    return _chroma_client

def get_collection(name: str = "documents"):
    client = get_chroma_client()
    try:
        return client.get_collection(name)
    except Exception:
        return client.create_collection(name)

def embed_texts(texts: List[str], model: str = None) -> List[List[float]]:
    global _st_model
    model = model or EMBED_MODEL
    if _st_model is None or getattr(_st_model, 'model_name', None) != model:
        _st_model = SentenceTransformer(model)
    embeddings = _st_model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return embeddings.tolist()

def add_documents(docs: List[Dict[str, Any]], collection_name: str = "documents"):
    """docs: list of {id, text, metadata}
    """
    col = get_collection(collection_name)
    texts = [d["text"] for d in docs]
    ids = [d["id"] for d in docs]
    metadatas = [d.get("metadata", {}) for d in docs]
    embeddings = embed_texts(texts)
    col.add(documents=texts, metadatas=metadatas, ids=ids, embeddings=embeddings)
    # persist if client supports it
    try:
        client = get_chroma_client()
        client.persist()
    except Exception:
        pass

def query_collection(query: str, n_results: int = 4, model: str = None, collection_name: str = "documents"):
    col = get_collection(collection_name)
    model = model or os.getenv("EMBED_MODEL", "text-embedding-3-small")
    q_emb = embed_texts([query], model=model)[0]
    results = col.query(query_embeddings=[q_emb], n_results=n_results, include=['documents','metadatas'])
    # results contains lists
    return results
