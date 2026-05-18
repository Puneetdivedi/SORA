"""Embeddings + vector store stubs for RAG readiness."""
from typing import List, Dict, Any

_vectors: Dict[str, List[float]] = {}

def embed_text(text: str) -> List[float]:
    # Placeholder: return a deterministic pseudo-vector based on hash
    import hashlib
    h = hashlib.sha256(text.encode('utf-8')).digest()
    # Convert bytes to small float vector
    return [b / 255.0 for b in h[:32]]

def upsert_vector(key: str, vector: List[float], metadata: Dict[str, Any] = None):
    _vectors[key] = vector

def query_similar(vector: List[float], top_k: int = 4):
    # naive cosine-sim search over stored vectors
    import math
    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))
    def norm(a):
        return math.sqrt(sum(x*x for x in a))
    results = []
    for k,v in _vectors.items():
        score = dot(vector, v) / (norm(vector)*norm(v)+1e-9)
        results.append((score,k))
    results.sort(reverse=True)
    return [k for _,k in results[:top_k]]
