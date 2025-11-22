import chromadb
from chromadb.config import Settings
from typing import List, Dict
import logging
from sentence_transformers import SentenceTransformer
import os

logger = logging.getLogger(__name__)

class RAGEngine:
    def __init__(self):
        self.chroma_client = chromadb.Client(Settings(
            persist_directory="/app/backend/chromadb_data",
            anonymized_telemetry=False
        ))
        
        try:
            self.collection = self.chroma_client.get_collection(name="hpc_documents")
            logger.info("Loaded existing HPC documents collection")
        except:
            self.collection = self.chroma_client.create_collection(
                name="hpc_documents",
                metadata={"description": "HPC documentation and knowledge base"}
            )
            logger.info("Created new HPC documents collection")
        
        # Use sentence-transformers for embeddings
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
    
    async def add_document(self, doc_id: str, text: str, metadata: Dict) -> bool:
        """Add document to RAG database"""
        try:
            # Split into chunks (simple chunking by paragraphs)
            chunks = [chunk.strip() for chunk in text.split('\n\n') if chunk.strip()]
            
            if not chunks:
                return False
            
            # Generate embeddings
            embeddings = self.embedder.encode(chunks).tolist()
            
            # Add to ChromaDB
            ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
            metadatas = [{**metadata, "chunk_id": i} for i in range(len(chunks))]
            
            self.collection.add(
                documents=chunks,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added document {doc_id} with {len(chunks)} chunks")
            return True
        except Exception as e:
            logger.error(f"Failed to add document: {e}")
            return False
    
    async def search(self, query: str, n_results: int = 5) -> List[str]:
        """Search for relevant documents"""
        try:
            query_embedding = self.embedder.encode([query]).tolist()
            
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )
            
            return results.get("documents", [[]])[0]
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def get_stats(self) -> Dict:
        """Get RAG database statistics"""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection.name
            }
        except:
            return {"total_chunks": 0, "collection_name": "N/A"}

rag_engine = RAGEngine()