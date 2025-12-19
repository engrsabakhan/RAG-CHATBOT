# backend/rag/llm.py
import requests
import logging
from config import settings
from typing import Tuple

logger = logging.getLogger("llm")

class LLMClient:
    """
    Minimal LLM client. Replace with openai/ollama/other integration.
    This example uses an HTTP POST to settings.LLM_API_URL if provided.
    If not provided, uses a small deterministic fallback.
    """

    def __init__(self, api_url: str | None = None, api_key: str | None = None):
        self.api_url = api_url or settings.LLM_API_URL
        self.api_key = api_key or settings.LLM_API_KEY

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        if not self.api_url:
            # Fallback local heuristic — replace with real model call in production
            return "Local fallback answer based on provided context: " + (prompt[:1000] + "...")

        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        payload = {"prompt": prompt, "max_tokens": max_tokens}
        resp = requests.post(self.api_url, json=payload, headers=headers, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        # adapt this depending on your LLM service response format
        return data.get("text") or data.get("answer") or data.get("output") or str(data)
