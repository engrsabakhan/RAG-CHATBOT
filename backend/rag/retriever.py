# backend/rag/retriever.py
from typing import List, Dict, Tuple
import numpy as np
from .embeddings import EmbeddingModel
from .vectordb import FaissIndex
from config import settings
import logging

logger = logging.getLogger("retriever")

class Retriever:
    def __init__(self, embedding_model: EmbeddingModel, index: FaissIndex):
        self.emb = embedding_model
        self.index = index

    def retrieve(self, query: str, top_k: int = None) -> List[Dict]:
        top_k = top_k or settings.TOP_K
        qv = self.emb.embed([query])[0]
        rows = self.index.search(qv, k=top_k)[0]
        # Each row element has meta with fields: 'text', 'doc_id', 'page', 'chunk_id'
        logger.debug("Retriever results: %s", rows)
        return rows

    def build_context(self, retrieved: List[Dict], max_chunks: int = None) -> Tuple[str, List[Dict]]:
        max_chunks = max_chunks or settings.MAX_CHUNKS
        chosen = retrieved[:max_chunks]
        context_text = "\n\n".join([f"(source: {r['meta'].get('doc_id')} page:{r['meta'].get('page')})\n{r['meta'].get('text')}" for r in chosen])
        sources = [{"title": r['meta'].get('doc_id'), "snippet": r['meta'].get('text')[:300], "meta": f"page {r['meta'].get('page')} (chunk {r['meta'].get('chunk_id')})", "score": r['score']} for r in chosen]
        return context_text, sources
