# backend/rag/splitter.py
import re
from typing import List, Dict

def simple_chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """
    Splits text into chunks by sentences-ish boundaries but ensures approximate chunk_size.
    """
    # naive sentence splitter — can be swapped for nltk/spacy if desired
    sentences = re.split(r'(?<=[\.\?\!]\s)', text)
    chunks = []
    cur = ""
    for s in sentences:
        if len(cur) + len(s) <= chunk_size:
            cur += s
        else:
            if cur:
                chunks.append(cur.strip())
            # If a single sentence is bigger than chunk_size, break it
            if len(s) > chunk_size:
                for i in range(0, len(s), chunk_size - overlap):
                    chunks.append(s[i:i + (chunk_size - overlap)].strip())
                cur = ""
            else:
                cur = s
    if cur:
        chunks.append(cur.strip())
    return chunks
