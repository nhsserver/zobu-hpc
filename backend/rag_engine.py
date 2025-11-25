import torch
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import logging
from typing import List, Dict, Optional
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)


class GPUEmbeddingFunction:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer('all-MiniLM-L6-v2', device=self.device)
        logger.info(f"Embedding model loaded on {self.device}")
    
    def __call__(self, input):
        embeddings = self.model.encode(input, convert_to_tensor=True, device=self.device)
        return embeddings.cpu().tolist()

class RAGEngine:
    def __init__(self):
        self.client = None
        self.collection = None
        self.initialized = False
        self._init_chromadb()

    def _init_chromadb(self):
        """Initialize ChromaDB with persistent storage"""
        try:
            # Create persistent storage directory
            persist_dir = Path(__file__).parent / "chromadb_data"
            persist_dir.mkdir(exist_ok=True)
            
            self.client = chromadb.PersistentClient(
                path=str(persist_dir),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True,
                    chroma_server_thread_pool_size=2
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection(name="zobu_docs")
                logger.info(f"Loaded existing collection with {self.collection.count()} chunks")
            except:
                self.collection = self.client.create_collection(
                    name="zobu_docs",
                    metadata={"description": "ZOBU HPC documentation"},
                    embedding_function=GPUEmbeddingFunction()
                )
                logger.info("Created new collection")
            
            self.initialized = True
            
            # GPU kullan
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"ChromaDB initialized on {self.device} at {persist_dir}")
        except Exception as e:
            logger.error(f"ChromaDB initialization failed: {e}")
            self.initialized = False

    async def add_document(self, doc_id: str, content: str, metadata: Dict) -> bool:
        """Add document to RAG system"""
        if not self.initialized:
            logger.warning("RAG engine not initialized")
            return False

        try:
            # Split content into chunks
            chunks = self._chunk_text(content, chunk_size=500, overlap=50)
            
            if not chunks:
                logger.warning(f"No chunks created for document {doc_id}")
                return False

            # Add each chunk to ChromaDB
            ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [{**metadata, "chunk_index": i, "doc_id": doc_id} for i in range(len(chunks))]
            
            self.collection.add(
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(chunks)} chunks for document {doc_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to add document to RAG: {e}")
            return False

    async def search(self, query: str, n_results: int = 3) -> List[str]:
        """Search for relevant documents"""
        if not self.initialized:
            return []

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results and results.get("documents"):
                return results["documents"][0]
            return []
        except Exception as e:
            logger.error(f"RAG search error: {e}")
            return []

    async def get_stats(self) -> Dict:
        """Get RAG statistics"""
        if not self.initialized:
            return {"total_chunks": 0, "status": "not_initialized"}

        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "status": "active"
            }
        except Exception as e:
            logger.error(f"Failed to get RAG stats: {e}")
            return {"total_chunks": 0, "status": "error"}

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            
            if chunk.strip():
                chunks.append(chunk)
            
            start += (chunk_size - overlap)

        return chunks

# Global instance
rag_engine = RAGEngine()


