import logging
import numpy as np
import faiss
from typing import List, Optional, Tuple
from sentence_transformers import SentenceTransformer
from config.settings import Settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for generating embeddings and managing FAISS indices"""
    
    def __init__(self):
        self.settings = Settings()
        self.model: Optional[SentenceTransformer] = None
        self.dimension: int = self.settings.embedding_dimension
    
    async def initialize(self):
        """Initialize the embedding model"""
        try:
            logger.info(f"Loading embedding model: {self.settings.embedding_model}")
            self.model = SentenceTransformer(self.settings.embedding_model)
            
            # Test the model
            test_embedding = self.model.encode(["test"])
            self.dimension = len(test_embedding[0])
            logger.info(f"Embedding model loaded successfully. Dimension: {self.dimension}")
            
        except Exception as e:
            logger.error(f"Error initializing embedding model: {str(e)}")
            raise
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List[List[float]]: List of embedding vectors
        """
        try:
            if not self.model:
                raise ValueError("Embedding model not initialized")
            
            if not texts:
                return []
            
            # Generate embeddings in batches
            embeddings = []
            batch_size = self.settings.batch_size
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                batch_embeddings = self.model.encode(batch, convert_to_numpy=True)
                embeddings.extend(batch_embeddings.tolist())
            
            logger.info(f"Generated embeddings for {len(texts)} texts")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    async def create_faiss_index(self, embeddings: List[List[float]]) -> faiss.Index:
        """
        Create a FAISS index from embeddings
        
        Args:
            embeddings: List of embedding vectors
            
        Returns:
            faiss.Index: FAISS index for similarity search
        """
        try:
            if not embeddings:
                raise ValueError("No embeddings provided")
            
            # Convert to numpy array
            embeddings_array = np.array(embeddings, dtype=np.float32)
            
            # Create FAISS index
            if self.settings.faiss_index_type == "IVFFlat":
                # Use IVF index for better performance with large datasets
                nlist = min(self.settings.faiss_nlist, len(embeddings) // 10)
                quantizer = faiss.IndexFlatIP(self.dimension)
                index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist, faiss.METRIC_INNER_PRODUCT)
                
                # Train the index
                if len(embeddings) >= nlist:
                    index.train(embeddings_array)
                
            else:
                # Use simple flat index for smaller datasets
                index = faiss.IndexFlatIP(self.dimension)
            
            # Add vectors to index
            index.add(embeddings_array)
            
            logger.info(f"Created FAISS index with {len(embeddings)} vectors")
            return index
            
        except Exception as e:
            logger.error(f"Error creating FAISS index: {str(e)}")
            raise
    
    async def search_similar(
        self, 
        query_embedding: List[float], 
        faiss_index: faiss.Index, 
        k: int = 5
    ) -> Tuple[List[int], List[float]]:
        """
        Search for similar embeddings using FAISS
        
        Args:
            query_embedding: Query embedding vector
            faiss_index: FAISS index to search in
            k: Number of results to return
            
        Returns:
            Tuple[List[int], List[float]]: Indices and similarity scores
        """
        try:
            if not faiss_index:
                raise ValueError("FAISS index not provided")
            
            # Convert query to numpy array
            query_array = np.array([query_embedding], dtype=np.float32)
            
            # Search
            scores, indices = faiss_index.search(query_array, k)
            
            # Convert to lists
            result_indices = indices[0].tolist()
            result_scores = scores[0].tolist()
            
            logger.info(f"Found {len(result_indices)} similar embeddings")
            return result_indices, result_scores
            
        except Exception as e:
            logger.error(f"Error searching FAISS index: {str(e)}")
            raise
    
    async def compute_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            float: Cosine similarity score (0-1)
        """
        try:
            # Convert to numpy arrays
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Compute cosine similarity
            similarity = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
            
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error computing similarity: {str(e)}")
            return 0.0
    
    async def batch_similarity_search(
        self, 
        query_embeddings: List[List[float]], 
        faiss_index: faiss.Index, 
        k: int = 5
    ) -> List[Tuple[List[int], List[float]]]:
        """
        Perform batch similarity search
        
        Args:
            query_embeddings: List of query embedding vectors
            faiss_index: FAISS index to search in
            k: Number of results per query
            
        Returns:
            List[Tuple[List[int], List[float]]]: List of (indices, scores) for each query
        """
        try:
            if not query_embeddings:
                return []
            
            # Convert to numpy array
            queries_array = np.array(query_embeddings, dtype=np.float32)
            
            # Batch search
            scores, indices = faiss_index.search(queries_array, k)
            
            # Convert results
            results = []
            for i in range(len(query_embeddings)):
                result_indices = indices[i].tolist()
                result_scores = scores[i].tolist()
                results.append((result_indices, result_scores))
            
            logger.info(f"Performed batch search for {len(query_embeddings)} queries")
            return results
            
        except Exception as e:
            logger.error(f"Error in batch similarity search: {str(e)}")
            raise
    
    def get_embedding_dimension(self) -> int:
        """Get the embedding dimension"""
        return self.dimension
    
    async def save_index(self, index: faiss.Index, filepath: str):
        """Save FAISS index to file"""
        try:
            faiss.write_index(index, filepath)
            logger.info(f"Saved FAISS index to {filepath}")
        except Exception as e:
            logger.error(f"Error saving FAISS index: {str(e)}")
            raise
    
    async def load_index(self, filepath: str) -> faiss.Index:
        """Load FAISS index from file"""
        try:
            index = faiss.read_index(filepath)
            logger.info(f"Loaded FAISS index from {filepath}")
            return index
        except Exception as e:
            logger.error(f"Error loading FAISS index: {str(e)}")
            raise
