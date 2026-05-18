"""
Lightweight adapter to call a local gork LLM runner HTTP endpoint.
This module provides a simple `query_model` function and a health check.
"""
import os
import requests
from typing import Optional, Dict, Any

GORK_URL = os.environ.get('GORK_URL', 'http://127.0.0.1:8080')

def health_check(timeout: float = 1.0) -> bool:
    try:
        r = requests.get(f"{GORK_URL}/health", timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False

def query_model(prompt: str, params: Optional[Dict[str, Any]] = None, timeout: float = 30.0) -> str:
    """Send prompt to local gork runner and return text response.

    This is a best-effort adapter; if gork is not available it raises an exception.
    """
    payload = {
        'prompt': prompt,
        'max_tokens': params.get('max_tokens', 512) if params else 512,
        'temperature': params.get('temperature', 0.2) if params else 0.2,
    }
    r = requests.post(f"{GORK_URL}/v1/generate", json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    # Expect model text in data['text'] or similar — make safe lookup
    if isinstance(data, dict):
        if 'text' in data:
            return data['text']
        if 'choices' in data and isinstance(data['choices'], list) and data['choices']:
            return data['choices'][0].get('text', '')
    return str(data)
