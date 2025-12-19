import faiss
import numpy as np
import json
import pickle
from pathlib import Path
from typing import List, Dict
import logging

logger = logging.getLogger("vectordb")

class FaissIndex:
    def __init__(self, dim: int = 384):
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)  # Inner product for cosine similarity
        self.metadatas = []  # List of dicts corresponding to vectors
    
    def add(self, vectors: np.ndarray, metadatas: List[Dict]):
        """Add vectors and metadata to index"""
        if len(vectors) != len(metadatas):
            raise ValueError("Vectors and metadatas must have same length")
        
        # Ensure vectors are normalized for cosine similarity
        faiss.normalize_L2(vectors)
        self.index.add(vectors.astype('float32'))
        self.metadatas.extend(metadatas)
        logger.info(f"Added {len(vectors)} vectors to index")
    
    def search(self, query_vector: np.ndarray, k: int = 5) -> List[List[Dict]]:
        """Search for k nearest neighbors"""
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)
        
        # Normalize query vector
        faiss.normalize_L2(query_vector)
        
        # Search
        distances, indices = self.index.search(query_vector.astype('float32'), k)
        
        results = []
        for dist_row, idx_row in zip(distances, indices):
            row = []
            for dist, idx in zip(dist_row, idx_row):
                if idx < 0 or idx >= len(self.metadatas):
                    continue
                row.append({
                    "score": float(dist),
                    "meta": self.metadatas[idx],
                    "index": int(idx)
                })
            results.append(row)
        
        return results
    
    def save(self, save_dir: Path):
        """Save index and metadata"""
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        index_path = save_dir / "index.faiss"
        faiss.write_index(self.index, str(index_path))
        
        # Save metadata
        metadata_path = save_dir / "metadata.json"
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(self.metadatas, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved index ({self.index.ntotal} vectors) to {save_dir}")
    
    @classmethod
    def load(cls, load_dir: Path, dim: int = 384):
        """Load existing index or create new one"""
        load_dir.mkdir(parents=True, exist_ok=True)
        
        instance = cls(dim)
        index_path = load_dir / "index.faiss"
        metadata_path = load_dir / "metadata.json"
        
        if index_path.exists() and metadata_path.exists():
            try:
                # Load FAISS index
                instance.index = faiss.read_index(str(index_path))
                
                # Load metadata
                with open(metadata_path, "r", encoding="utf-8") as f:
                    instance.metadatas = json.load(f)
                
                logger.info(f"Loaded index with {instance.index.ntotal} vectors from {load_dir}")
            except Exception as e:
                logger.error(f"Failed to load index: {e}")
                # Create fresh index on error
                instance.index = faiss.IndexFlatIP(dim)
                instance.metadatas = []
        else:
            logger.info(f"No existing index found. Created new empty index.")
        
        return instance
    
    def get_total_vectors(self) -> int:
        """Get number of vectors in index"""
        return self.index.ntotal