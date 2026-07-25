"""
LLM Interface - communicates with Ollama for local inference.
"""

import httpx
import json
from typing import Optional

OLLAMA_BASE_URL = "http://localhost:11434"


async def query_llm(prompt: str, model: str = "mistral", system_prompt: Optional[str] = None) -> str:
    """
    Send a prompt to Ollama and return the response.
    Uses the /api/generate endpoint with streaming disabled.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": 1024,
        },
    }
    if system_prompt:
        payload["system"] = system_prompt

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "").strip()


async def check_ollama_health() -> bool:
    """Check if Ollama is running."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return response.status_code == 200
    except Exception:
        return False


async def list_models() -> list:
    """List available models in Ollama."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
            data = response.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []
