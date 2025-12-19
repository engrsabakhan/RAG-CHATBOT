# rag/__init__.py - MINIMAL VERSION
# Don't import anything that needs FAISS

# Only import what actually works
from .loader import extract_text_from_pdf
from .splitter import simple_chunk_text
from .llm import LLMClient

# Don't import: embeddings, vectordb, retriever, or the old pipeline