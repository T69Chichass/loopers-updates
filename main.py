from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
import time
import logging
from typing import List, Dict, Any
import uvicorn

from models.request_models import QueryRequest, QueryResponse, QueryResult
from services.document_processor import DocumentProcessor
from services.query_engine import QueryEngine
from services.auth_service import AuthService
from config.settings import Settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app with performance optimizations
app = FastAPI(
    title="LLM-Powered Intelligent Query–Retrieval System",
    description="Advanced document processing and query retrieval for insurance, legal, HR, and compliance domains",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
settings = Settings()

# Initialize services
auth_service = AuthService()
document_processor = DocumentProcessor()
query_engine = QueryEngine()

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting LLM-Powered Intelligent Query–Retrieval System")
    await document_processor.initialize()
    await query_engine.initialize()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "LLM-Powered Intelligent Query–Retrieval System",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check with performance metrics"""
    return {
        "status": "healthy",
        "services": {
            "document_processor": "ready",
            "query_engine": "ready",
            "embedding_model": "ready"
        },
        "enhancements": {
            "chain_of_thought": "enabled",
            "few_shot_learning": "enabled",
            "enhanced_search": "15 sections per query",
            "multi_strategy_retrieval": "enabled",
            "confidence_calibration": "enhanced"
        },
        "performance": {
            "embedding_model": "all-mpnet-base-v2 (768d)",
            "llm_model": "gemini-1.5-flash",
            "max_context_length": "8000 tokens",
            "similarity_threshold": "0.5"
        }
    }

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify API token"""
    token = credentials.credentials
    if not auth_service.verify_token(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API token"
        )
    return token

@app.post("/hackrx/run", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    token: str = Depends(verify_token)
):
    """
    Process documents and answer questions using LLM-powered analysis
    
    This endpoint:
    1. Downloads and processes the provided document
    2. Generates embeddings for semantic search
    3. Processes each question using contextual retrieval
    4. Returns structured responses with confidence scores
    
    Performance Optimizations:
    - Enhanced semantic search with 15 sections per query
    - Chain-of-thought reasoning for better accuracy
    - Few-shot learning examples for insurance documents
    - Multi-strategy section retrieval
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing query request with {len(request.questions)} questions")
        
        # Process document with enhanced processing
        logger.info("Processing document with enhanced extraction...")
        document_data = await document_processor.process_document(request.documents)
        
        # Process questions with enhanced accuracy
        logger.info("Processing questions with chain-of-thought reasoning...")
        results = []
        
        for question in request.questions:
            result = await query_engine.process_question(
                question=question,
                document_data=document_data
            )
            results.append(result)
        
        processing_time = time.time() - start_time
        
        response = QueryResponse(
            status="success",
            results=results,
            processing_time=round(processing_time, 2),
            document_metadata=document_data.metadata
        )
        
        logger.info(f"Enhanced query processing completed in {processing_time:.2f} seconds")
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )

@app.post("/hackrx/process-document")
async def process_document_only(
    document_url: str,
    token: str = Depends(verify_token)
):
    """Process document and return metadata without querying"""
    try:
        document_data = await document_processor.process_document(document_url)
        return {
            "status": "success",
            "metadata": document_data.metadata,
            "sections_count": len(document_data.sections)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        workers=1,  # Single worker for development
        loop="asyncio"
    )
