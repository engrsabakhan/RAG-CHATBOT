# rag/embeddings.py - SIMPLIFIED VERSION
import os
import numpy as np
from typing import List
from config import settings

class EmbeddingModel:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or "all-MiniLM-L6-v2"
        
        # Lazy import to avoid version conflicts
        try:
            from sentence_transformers import SentenceTransformer
            print(f"Loading model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            self._has_model = True
        except Exception as e:
            print(f"Warning: Could not load SentenceTransformer: {e}")
            print("Using dummy embeddings for testing")
            self._has_model = False
            self.dummy_dim = 384  # Dimension of all-MiniLM-L6-v2

    def embed(self, texts: List[str]) -> np.ndarray:
        """
        Returns numpy array (n, dim)
        """
        if self._has_model:
            embs = self.model.encode(
                texts, 
                show_progress_bar=False, 
                convert_to_numpy=True, 
                normalize_embeddings=True
            )
            return embs
        else:
            # Return dummy embeddings for testing
            n = len(texts)
            dim = self.dummy_dim
            # Create random but deterministic embeddings
            np.random.seed(42)
            embs = np.random.randn(n, dim).astype('float32')
            # Normalize
            norms = np.linalg.norm(embs, axis=1, keepdims=True)
            embs = embs / (norms + 1e-10)
            return embs