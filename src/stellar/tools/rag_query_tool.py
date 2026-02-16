"""RAG Query Tool for policy retrieval

Queries FAISS vector index for applicable compliance policies.
"""

from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class RAGQueryTool:
    """
    Retrieval-Augmented Generation tool for compliance policy queries.
    
    Uses sentence-transformers for embedding and FAISS for vector search.
    """
    
    def __init__(self, faiss_index_path: str, embedding_model: str):
        """
        Initialize RAG query tool.
        
        Args:
            faiss_index_path: Path to FAISS index file
            embedding_model: Sentence transformer model name
        """
        self.faiss_index_path = faiss_index_path
        self.embedding_model = embedding_model
        self.faiss_index = None
        self.embedder = None
        self.policy_metadata = {}
        
        logger.info(f"RAG Query tool initialized: {embedding_model}")
    
    async def query(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query FAISS index for applicable compliance policies.
        
        Args:
            query_text: Natural language query
            top_k: Number of top results to return
        
        Returns:
            List of matching policies with metadata
        """
        
        try:
            # Load FAISS index if not already loaded
            if self.faiss_index is None:
                await self._load_index()
            
            # Embed query
            query_embedding = await self._embed_text(query_text)
            
            # Search FAISS index
            distances, indices = self.faiss_index.search(
                query_embedding.reshape(1, -1),
                top_k
            )
            
            # Retrieve policy metadata
            results = []
            for idx in indices[0]:
                if idx in self.policy_metadata:
                    policy = self.policy_metadata[idx].copy()
                    policy['distance'] = float(distances[0][list(indices[0]).index(idx)])
                    results.append(policy)
            
            logger.debug(f"RAG query returned {len(results)} policies")
            return results
            
        except Exception as e:
            logger.error(f"RAG query failed: {str(e)}")
            return []
    
    async def _load_index(self):
        """Load FAISS index from disk"""
        
        try:
            import faiss
            self.faiss_index = faiss.read_index(self.faiss_index_path)
            logger.info(f"FAISS index loaded: {self.faiss_index_path}")
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {str(e)}")
            raise
    
    async def _embed_text(self, text: str) -> Any:
        """Embed text using sentence-transformers"""
        
        try:
            from sentence_transformers import SentenceTransformer
            
            if self.embedder is None:
                self.embedder = SentenceTransformer(self.embedding_model)
            
            embedding = self.embedder.encode(text)
            return embedding
            
        except Exception as e:
            logger.error(f"Text embedding failed: {str(e)}")
            raise
    
    async def add_policy(self, policy_id: str, policy_text: str, metadata: Dict[str, Any]):
        """Add policy to index (for initialization)"""
        
        # This would be called during index setup
        self.policy_metadata[len(self.policy_metadata)] = {
            "id": policy_id,
            "text": policy_text,
            "metadata": metadata
        }
