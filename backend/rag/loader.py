# rag/loader.py - UPDATED FOR WINDOWS
from pathlib import Path
from typing import List, Tuple
import PyPDF2

def extract_text_from_pdf(path: Path) -> List[Tuple[int, str]]:
    """
    Extracts text per page using PyPDF2 (Windows compatible).
    Returns list of (page_no, text).
    """
    pages = []
    
    try:
        print(f"Extracting PDF: {path.name}")
        
        with open(path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            
            for page_num in range(len(reader.pages)):
                try:
                    page = reader.pages[page_num]
                    text = page.extract_text()
                    
                    if text and text.strip():  # Only add non-empty pages
                        clean_text = ' '.join(text.strip().split())
                        pages.append((page_num + 1, clean_text))
                        print(f"  Page {page_num + 1}: {len(clean_text)} chars")
                    
                except Exception as e:
                    print(f"  Error on page {page_num + 1}: {e}")
                    continue
        
        print(f"Total pages extracted: {len(pages)}")
        return pages
        
    except Exception as e:
        print(f"Fatal error extracting PDF {path.name}: {e}")
        # Return empty to avoid crash
        return []