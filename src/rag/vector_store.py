"""
Medical Vector Store
Store and index medical knowledge using FAISS/Milvus
"""

import numpy as np
import faiss
from typing import List, Dict, Optional, Any, Tuple
from pathlib import Path
from sentence_transformers import SentenceTransformer
from loguru import logger
import pickle

from ..config import get_config


class MedicalVectorStore:
    """
    Vector database for medical knowledge
    Supports FAISS, Milvus, ChromaDB
    """
    
    def __init__(self, config: Optional[Any] = None):
        self.config = config or get_config()
        self.embedding_model = None
        self.index = None
        self.documents = []
        self.metadata = []
        
    def initialize_embedding_model(self, model_name: str = None):
        """
        Initialize embedding model
        
        Args:
            model_name: Embedding model name
        """
        model_name = model_name or self.config.embedding_model
        logger.info(f"Loading embedding model: {model_name}")
        
        try:
            self.embedding_model = SentenceTransformer(model_name)
            logger.info("Embedding model loaded")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def create_faiss_index(self, dimension: int = 384, index_type: str = "flat"):
        """
        Create FAISS index
        
        Args:
            dimension: Embedding dimension
            index_type: Index type (flat, ivf, hnsw)
        """
        logger.info(f"Creating FAISS index: {index_type}")
        
        if index_type == "flat":
            self.index = faiss.IndexFlatL2(dimension)
        elif index_type == "ivf":
            # IVF index for faster search
            quantizer = faiss.IndexFlatL2(dimension)
            self.index = faiss.IndexIVFFlat(quantizer, dimension, 100)
        elif index_type == "hnsw":
            # HNSW for best search quality
            self.index = faiss.IndexHNSWFlat(dimension, 32)
        else:
            raise ValueError(f"Unknown index type: {index_type}")
        
        logger.info(f"FAISS index created with dimension {dimension}")
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for texts
        
        Args:
            texts: List of texts to embed
            
        Returns:
            Numpy array of embeddings
        """
        if self.embedding_model is None:
            self.initialize_embedding_model()
        
        logger.info(f"Embedding {len(texts)} texts")
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        return embeddings
    
    def add_documents(self, 
                     documents: List[str],
                     metadata: Optional[List[Dict]] = None):
        """
        Add documents to vector store
        
        Args:
            documents: List of document texts
            metadata: Optional metadata for each document
        """
        logger.info(f"Adding {len(documents)} documents to vector store")
        
        # Generate embeddings
        embeddings = self.embed_texts(documents)
        
        # Initialize index if needed
        if self.index is None:
            dimension = embeddings.shape[1]
            self.create_faiss_index(dimension=dimension)
        
        # Train index if needed (for IVF)
        if isinstance(self.index, faiss.IndexIVFFlat) and not self.index.is_trained:
            logger.info("Training IVF index")
            self.index.train(embeddings)
        
        # Add to index
        self.index.add(embeddings)
        
        # Store documents and metadata
        self.documents.extend(documents)
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{} for _ in documents])
        
        logger.info(f"Total documents in store: {len(self.documents)}")
    
    def search(self, 
              query: str,
              k: int = 5) -> List[Tuple[str, float, Dict]]:
        """
        Search for similar documents
        
        Args:
            query: Query text
            k: Number of results to return
            
        Returns:
            List of tuples (document, score, metadata)
        """
        if self.index is None or len(self.documents) == 0:
            logger.warning("Vector store is empty")
            return []
        
        # Embed query
        query_embedding = self.embed_texts([query])
        
        # Search
        distances, indices = self.index.search(query_embedding, k)
        
        # Prepare results
        results = []
        for i, (idx, dist) in enumerate(zip(indices[0], distances[0])):
            if idx < len(self.documents):
                results.append((
                    self.documents[idx],
                    float(dist),
                    self.metadata[idx]
                ))
        
        logger.info(f"Found {len(results)} similar documents")
        return results
    
    def save(self, path: Path):
        """
        Save vector store to disk
        
        Args:
            path: Directory path to save
        """
        path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        if self.index is not None:
            faiss.write_index(self.index, str(path / "index.faiss"))
        
        # Save documents and metadata
        with open(path / "documents.pkl", "wb") as f:
            pickle.dump({
                "documents": self.documents,
                "metadata": self.metadata
            }, f)
        
        logger.info(f"Vector store saved to {path}")
    
    def load(self, path: Path):
        """
        Load vector store from disk
        
        Args:
            path: Directory path to load from
        """
        # Load FAISS index
        index_path = path / "index.faiss"
        if index_path.exists():
            self.index = faiss.read_index(str(index_path))
        
        # Load documents and metadata
        docs_path = path / "documents.pkl"
        if docs_path.exists():
            with open(docs_path, "rb") as f:
                data = pickle.load(f)
                self.documents = data["documents"]
                self.metadata = data["metadata"]
        
        # Initialize embedding model
        self.initialize_embedding_model()
        
        logger.info(f"Vector store loaded from {path}")
        logger.info(f"Loaded {len(self.documents)} documents")
    
    def add_medical_guidelines(self, guidelines: List[Dict]):
        """
        Add medical guidelines to vector store
        
        Args:
            guidelines: List of guideline dictionaries
        """
        documents = []
        metadata = []
        
        for guideline in guidelines:
            text = f"{guideline.get('title', '')}\n{guideline.get('content', '')}"
            documents.append(text)
            metadata.append({
                "type": "guideline",
                "source": guideline.get('source', ''),
                "year": guideline.get('year', ''),
                "organization": guideline.get('organization', '')
            })
        
        self.add_documents(documents, metadata)
        logger.info(f"Added {len(guidelines)} medical guidelines")
