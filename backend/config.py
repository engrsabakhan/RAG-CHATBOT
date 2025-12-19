from pathlib import Path
import os

class Settings:
    # App name
    APP_NAME: str = "RAG Chatbot"
    
    # Directory where uploaded files will be saved
    UPLOAD_DIR: Path = Path("data/uploads")
    
    # Directory for FAISS index
    INDEX_DIR: Path = Path("data/faiss_index")
    
    # Index file names
    INDEX_FILE: str = "index.faiss"
    METADATA_FILE: str = "metadata.json"
    
    # Maximum upload size in MB
    MAX_UPLOAD_SIZE_MB: int = 50
    
    # Maximum number of chunks to use when answering a query
    MAX_CHUNKS: int = 5
    
    # Embedding model
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # LLM settings
    LLM_API_URL: str = ""  # Leave empty for fallback
    LLM_API_KEY: str = ""

# Create instance
settings = Settings()