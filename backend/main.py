import logging
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pathlib import Path
from typing import Optional, List, Dict
import uvicorn

from config import settings
from rag.pipeline import RAGPipeline


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("rag-backend")

# Create directories
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.INDEX_DIR.mkdir(parents=True, exist_ok=True)

# Initialize FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description="RAG Chatbot Backend",
    version="1.0.0"
)

# Enable CORS for frontend
# In main.py, change CORS to:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],  # Add this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline - NO parameters needed!
try:
    pipeline = RAGPipeline()  # <-- FIXED: No settings parameter
    logger.info("RAG Pipeline initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize RAG Pipeline: {e}")
    traceback.print_exc()
    pipeline = None

# Pydantic models
class AskRequest(BaseModel):
    query: str
    max_chunks: Optional[int] = settings.MAX_CHUNKS

class AskResponse(BaseModel):
    answer: str
    sources: List[dict] = []

class StatusResponse(BaseModel):
    status: str
    pipeline: Optional[dict] = None
    directories: dict

# Health check endpoint
@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "status": "running",
        "endpoints": {
            "upload": "POST /upload",
            "ask": "POST /ask",
            "status": "GET /status",
            "health": "GET /health"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    if pipeline is None:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": "Pipeline not initialized"}
        )
    
    return {"status": "healthy", "pipeline": pipeline.get_stats()}

@app.get("/status")
async def get_status():
    """Get system status"""
    if pipeline is None:
        return StatusResponse(
            status="error",
            pipeline=None,
            directories={
                "upload_dir": str(settings.UPLOAD_DIR),
                "index_dir": str(settings.INDEX_DIR)
            }
        )
    
    return StatusResponse(
        status="ready",
        pipeline=pipeline.get_stats(),
        directories={
            "upload_dir": str(settings.UPLOAD_DIR),
            "index_dir": str(settings.INDEX_DIR)
        }
    )

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a PDF file for processing
    """
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Pipeline not initialized")
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Check file size
    contents = await file.read()
    file_size_mb = len(contents) / (1024 * 1024)
    
    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({file_size_mb:.1f} MB). Max {settings.MAX_UPLOAD_SIZE_MB} MB."
        )
    
    # Save uploaded file
    safe_filename = Path(file.filename).name.replace(" ", "_")
    save_path = settings.UPLOAD_DIR / safe_filename
    
    try:
        # Write file
        with open(save_path, "wb") as f:
            f.write(contents)
        logger.info(f"File saved to: {save_path}")
        
        # Process the document
        stats = pipeline.ingest_document(save_path)
        
        return {
            "status": "success",
            "message": f"File '{file.filename}' uploaded and processed successfully",
            "stats": stats,
            "filename": safe_filename
        }
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        traceback.print_exc()
        
        # Clean up if file was saved but processing failed
        if save_path.exists():
            try:
                save_path.unlink()
            except:
                pass
        
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")

@app.post("/ask", response_model=AskResponse)
async def ask_question(req: AskRequest = Body(...)):
    """
    Ask a question based on uploaded documents
    """
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Pipeline not initialized")
    
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        logger.info(f"Received query: {query}")
        answer, sources = pipeline.query(query, max_chunks=req.max_chunks)
        
        return AskResponse(
            answer=answer,
            sources=sources
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )