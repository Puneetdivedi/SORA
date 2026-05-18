"""
AI orchestration layer for Sora.
Provides conversation memory, RAG/embedding stubs, and a simple `respond` function.
"""
from typing import List, Dict, Any
from .gork_adapter import query_model, health_check
from datetime import datetime
import uuid
from . import database
from . import embeddings
import asyncio

# In-memory cache for quick access; authoritative store is DB
_conversations: Dict[str, List[Dict[str, Any]]] = {}

def start_conversation(user_id: str = None) -> str:
    conv_id = str(uuid.uuid4())
    _conversations[conv_id] = []
    return conv_id

def append_message(conv_id: str, role: str, text: str, ts: str = None):
    entry = {
        'role': role,
        'text': text,
        'ts': ts or datetime.utcnow().isoformat()
    }
    _conversations.setdefault(conv_id, []).append(entry)
    # persist to DB
    try:
        database.add_conversation_message(conv_id, role, text, entry['ts'])
    except Exception:
        # DB persistence should not block runtime; log silently for now
        pass

def get_history(conv_id: str) -> List[Dict[str, Any]]:
    # Try DB first
    try:
        rows = database.get_conversation_history(conv_id)
        if rows:
            # map DB rows to expected format
            return [{'role': r['role'], 'text': r['content'], 'ts': r['created_at']} for r in rows]
    except Exception:
        pass

    return _conversations.get(conv_id, [])

def respond(conv_id: str, user_message: str, context: Dict[str, Any] = None) -> str:
    """High-level respond function that consults memory and queries model.

    This function composes a prompt from recent history and queries the local model (gork).
    Conversation messages are persisted to the local SQLite DB via `database`.
    """
    if conv_id not in _conversations:
        _conversations[conv_id] = []

    append_message(conv_id, 'user', user_message)

    # Build a simple prompt with recent history
    history = get_history(conv_id)[-8:]
    prompt_parts = []
    for m in history:
        prompt_parts.append(f"{m['role'].upper()}: {m['text']}")

    # RAG: embed the user message and fetch similar docs
    try:
        qvec = embeddings.embed_text(user_message)
        similar_keys = embeddings.query_similar(qvec, top_k=3)
        retrieved = []
        for k in similar_keys:
            doc = database.get_rag_doc_by_key(k)
            if doc:
                retrieved.append(doc['content'])
        if retrieved:
            prompt_parts.insert(0, "RETRIEVED: " + "\n---\n".join(retrieved))
    except Exception:
        # if embeddings fail, continue without RAG
        pass

    prompt_parts.append(f"ASSISTANT: ")
    prompt = "\n".join(prompt_parts)

    # If gork is available, query it; otherwise fallback
    try:
        if health_check():
            resp = query_model(prompt, params={'max_tokens': 300, 'temperature': 0.2})
            # some adapters return dicts
            if isinstance(resp, dict) and 'text' in resp:
                resp = resp['text']
        else:
            resp = "I am offline right now. I will answer when my model is available."
    except Exception as e:
        resp = f"Error querying model: {e}"

    append_message(conv_id, 'assistant', resp)
    return resp


async def respond_stream(conv_id: str, user_message: str):
    """Asynchronous streaming responder. Yields partial chunks of the assistant reply.

    This is a simulated streamer for environments where the model does not stream.
    If the adapter supports streaming, replace logic to stream model tokens.
    """
    # ensure message is recorded
    append_message(conv_id, 'user', user_message)

    # build prompt same as respond
    history = get_history(conv_id)[-8:]
    prompt_parts = []
    for m in history:
        prompt_parts.append(f"{m['role'].upper()}: {m['text']}")
    try:
        qvec = embeddings.embed_text(user_message)
        similar_keys = embeddings.query_similar(qvec, top_k=3)
        retrieved = []
        for k in similar_keys:
            doc = database.get_rag_doc_by_key(k)
            if doc:
                retrieved.append(doc['content'])
        if retrieved:
            prompt_parts.insert(0, "RETRIEVED: " + "\n---\n".join(retrieved))
    except Exception:
        pass
    prompt_parts.append("ASSISTANT: ")
    prompt = "\n".join(prompt_parts)

    # Query model (synchronous) and then stream simulated chunks
    try:
        if health_check():
            resp = query_model(prompt, params={'max_tokens': 300, 'temperature': 0.2})
            if isinstance(resp, dict) and 'text' in resp:
                full_text = resp['text']
            else:
                full_text = str(resp)
        else:
            full_text = "I am offline right now. I will answer when my model is available."
    except Exception as e:
        full_text = f"Error querying model: {e}"

    # Simulate streaming by splitting into sentences or chunks
    import re
    parts = re.split(r'(\.|\n)', full_text)
    chunk = ''
    for p in parts:
        chunk += p
        # yield progressively when chunk grows
        if len(chunk) > 40:
            yield chunk
            await asyncio.sleep(0.08)
            chunk = ''
    if chunk:
        yield chunk

    # final result persisted
    append_message(conv_id, 'assistant', full_text)
