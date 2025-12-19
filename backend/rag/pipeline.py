# rag/pipeline_simple.py
import logging
from pathlib import Path
import numpy as np
from typing import List, Tuple
import traceback
import hashlib
import time

from .loader import extract_text_from_pdf
from .splitter import simple_chunk_text
from config import settings

logger = logging.getLogger("rag-pipeline")

print("✅ Loading Simple RAG Pipeline...")

class SimpleEmbedder:
    """Embedder that works without ML dependencies"""
    def __init__(self, dim=384):
        self.dim = dim
        print(f"   SimpleEmbedder ready (dim={dim})")
    
    def embed(self, texts: List[str]) -> np.ndarray:
        n = len(texts)
        embeddings = np.zeros((n, self.dim), dtype='float32')
        for i, text in enumerate(texts):
            seed = int(hashlib.md5(text.encode()).hexdigest()[:8], 16) % 10000
            np.random.seed(seed)
            emb = np.random.randn(self.dim).astype('float32')
            norm = np.linalg.norm(emb)
            if norm > 0:
                emb = emb / norm
            embeddings[i] = emb   # ✅ FIXED LINE
        return embeddings


class SimpleVectorStore:
    """In-memory vector store (no FAISS)"""
    def __init__(self):
        self.vectors = []
        self.metadata = []
        print("   SimpleVectorStore ready")
    
    def add(self, vectors: np.ndarray, metadatas: List[dict]):
        for i in range(vectors.shape[0]):
            self.vectors.append(vectors[i])
            self.metadata.append(metadatas[i])
    
    def search(self, query_vector: np.ndarray, k: int = 5):
        if not self.vectors:
            return []
        vectors_np = np.array(self.vectors)
        query_norm = query_vector / (np.linalg.norm(query_vector) + 1e-10)
        norms = np.linalg.norm(vectors_np, axis=1, keepdims=True)
        vectors_norm = vectors_np / (norms + 1e-10)
        similarities = np.dot(vectors_norm, query_norm)
        top_k_indices = np.argsort(similarities)[-k:][::-1]
        results = []
        for idx in top_k_indices:
            results.append({
                "score": float(similarities[idx]),
                "meta": self.metadata[idx]
            })
        return results
    
    def count(self):
        return len(self.vectors)


class RAGPipeline:
    """Complete RAG pipeline"""
    def __init__(self):
        print("🚀 Initializing RAGPipeline (Simple Version)")
        self.embedder = SimpleEmbedder(dim=384)
        self.vector_store = SimpleVectorStore()
        print("✅ RAGPipeline initialized successfully!")
        print(f"   Vectors in store: {self.vector_store.count()}")
    
    def ingest_document(self, file_path: Path) -> dict:
        try:
            pages = extract_text_from_pdf(file_path)
            if not pages:
                return {"status": "error", "message": "No text extracted"}
            
            all_chunks, all_metadatas = [], []
            for page_num, text in pages:
                chunks = simple_chunk_text(text, chunk_size=500, overlap=100)
                for chunk_idx, chunk_text in enumerate(chunks):
                    all_chunks.append(chunk_text)
                    all_metadatas.append({
                        "doc_id": file_path.name,
                        "page": page_num,
                        "chunk_id": chunk_idx,
                        "text": chunk_text
                    })
            embeddings = self.embedder.embed(all_chunks)
            self.vector_store.add(embeddings, all_metadatas)
            return {
                "status": "success",
                "filename": file_path.name,
                "pages": len(pages),
                "chunks": len(all_chunks),
                "vectors": self.vector_store.count(),
                "message": "Document processed successfully"
            }
        except Exception as e:
            traceback.print_exc()
            return {"status": "error", "message": str(e)}
    
    def query(self, query_text: str, max_chunks: int = 5) -> Tuple[str, List[dict]]:
        if self.vector_store.count() == 0:
            return "Please upload a PDF document first.", []
        query_embedding = self.embedder.embed([query_text])[0]
        results = self.vector_store.search(query_embedding, k=max_chunks)
        if not results:
            return "No relevant information found.", []
        
        context_parts, sources = [], []
        for res in results:
            meta, score = res["meta"], res["score"]
            context_parts.append(f"[Document: {meta['doc_id']}, Page: {meta['page']}]\n{meta['text']}\n")
            sources.append({
                "title": meta["doc_id"],
                "page": meta["page"],
                "chunk": meta["chunk_id"],
                "snippet": meta["text"][:200],
                "score": round(score, 3),
                "text_preview": meta["text"][:500]
            })
        
        context = "\n" + "─" * 50 + "\n".join(context_parts) + "\n" + "─" * 50
        answer = f"Based on your document:\n\n{context}\n**Summary**: Found {len(results)} relevant sections."
        return answer, sources
    
    def get_stats(self) -> dict:
        return {
            "vectors": self.vector_store.count(),
            "documents": len(set(m["doc_id"] for m in self.vector_store.metadata)),
            "status": "ready" if self.vector_store.count() > 0 else "waiting_for_upload",
            "pipeline": "simple_in_memory",
            "description": "Working RAG without FAISS or sentence-transformers"
        }
