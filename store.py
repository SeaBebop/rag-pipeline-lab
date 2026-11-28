"""Shared by ingest and query: one embedding model, one vector database."""
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

DB_PATH = "chroma_db"
COLLECTION = "papers"

# Runs locally (ONNX). Ingest and query MUST use the same model, so both import it from here.
EMBED_MODEL = "all-MiniLM-L6-v2"
_embedder = DefaultEmbeddingFunction()


def embed(texts: list[str]) -> list[list[float]]:
    return [list(map(float, v)) for v in _embedder(texts)]


def get_collection(reset: bool = False):
    client = chromadb.PersistentClient(path=DB_PATH)
    if reset:
        try:
            client.delete_collection(COLLECTION)
        except Exception:
            pass
    # Cosine distance: 0 = identical direction, larger = less similar.
    return client.get_or_create_collection(COLLECTION, configuration={"hnsw": {"space": "cosine"}})
