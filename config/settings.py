import os
from typing import Optional
from pydantic_settings import BaseSettings

# Import API keys from separate file
try:
    from config.api_keys import GEMINI_API_KEY, API_TOKEN
except ImportError:
    # Fallback values if api_keys.py doesn't exist
    GEMINI_API_KEY = None
    API_TOKEN = "66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    api_title: str = "LLM-Powered Intelligent Query–Retrieval System"
    api_version: str = "1.0.0"
    debug: bool = False
    
    # Security
    api_token: str = "66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
    
    # Gemini Configuration
    gemini_api_key: Optional[str] = GEMINI_API_KEY
    gemini_model: str = "gemini-1.5-flash"  # Free tier model with good performance
    gemini_temperature: float = 0.05  # Lower for more consistent answers
    gemini_max_tokens: int = 4096  # Increased for better responses
    
    # Embedding Configuration
    embedding_model: str = "sentence-transformers/all-mpnet-base-v2"  # Better quality embeddings
    embedding_dimension: int = 768  # Higher dimension for better semantic understanding
    max_chunk_size: int = 1500  # Larger chunks for better context
    chunk_overlap: int = 200  # More overlap to avoid missing information
    
    # FAISS Configuration
    faiss_index_path: str = "./embeddings/"
    faiss_index_type: str = "IVFFlat"
    faiss_nlist: int = 100
    
    # Document Processing
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    supported_formats: list = [".pdf", ".docx", ".txt", ".eml"]
    temp_dir: str = "./temp/"
    
    # Query Processing
    max_questions_per_request: int = 20
    similarity_threshold: float = 0.5  # Lower threshold to capture more relevant sections
    max_context_length: int = 8000  # Increase context window for better understanding
    
    # Performance
    batch_size: int = 32
    cache_embeddings: bool = True
    model_cache_dir: str = "./models/"
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
