from fastapi import FastAPI, APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import aiofiles

# Import custom modules (temporarily disabled for disk space)
# from ssh_manager import ssh_manager  # Geçici kapalı
from ollama_client import ollama_client
from rag_engine import rag_engine
from document_processor import document_processor
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')  # ← Bu satırı ekleyebilirsiniz

# Custom modüller
# from ssh_manager import ssh_manager  # Geçici kapalı
from ollama_client import ollama_client

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="ZOBU - HPC AI Management System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Pydantic Models
class Cluster(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    host: str
    username: str
    description: Optional[str] = None
    status: str = "disconnected"
    hardware_info: Optional[dict] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ClusterCreate(BaseModel):
    name: str
    host: str
    username: str
    password: Optional[str] = None
    key_file: Optional[str] = None
    description: Optional[str] = None

class AIQuery(BaseModel):
    query: str
    cluster_id: Optional[str] = None
    use_rag: bool = True

class AIResponse(BaseModel):
    response: str
    sources: List[str] = []

class Document(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_type: str
    content: str
    metadata: dict = {}
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CommandExecution(BaseModel):
    cluster_id: str
    command: str

# API Routes
@api_router.get("/")
async def root():
    return {"message": "ZOBU HPC AI Management System", "version": "1.0.0"}

@api_router.get("/health")
async def health_check():
    """System health check"""
    ollama_status = await ollama_client.check_status()
    rag_stats = await rag_engine.get_stats()
    
    return {
        "status": "healthy",
        "ollama_connected": ollama_status,
        "rag_documents": rag_stats.get("total_chunks", 0),
        "database_connected": True
    }

# Cluster Management
@api_router.post("/clusters", response_model=Cluster)
async def create_cluster(cluster: ClusterCreate):
    """Add new cluster"""
    cluster_obj = Cluster(**cluster.model_dump(exclude={"password", "key_file"}))
    
    # Try to connect
    connected = await ssh_manager.connect(
        cluster_obj.id,
        cluster.host,
        cluster.username,
        cluster.password,
        cluster.key_file
    )
    
    if connected:
        cluster_obj.status = "connected"
        # Discover hardware
        hardware_info = await ssh_manager.discover_hardware(cluster_obj.id)
        cluster_obj.hardware_info = hardware_info
    
    # Save to database
    doc = cluster_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.clusters.insert_one(doc)
    
    return cluster_obj

@api_router.get("/clusters", response_model=List[Cluster])
async def get_clusters():
    """Get all clusters"""
    clusters = await db.clusters.find({}, {"_id": 0}).to_list(1000)
    
    for cluster in clusters:
        if isinstance(cluster.get('created_at'), str):
            cluster['created_at'] = datetime.fromisoformat(cluster['created_at'])
    
    return clusters

@api_router.get("/clusters/{cluster_id}", response_model=Cluster)
async def get_cluster(cluster_id: str):
    """Get cluster details"""
    cluster = await db.clusters.find_one({"id": cluster_id}, {"_id": 0})
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")
    
    if isinstance(cluster.get('created_at'), str):
        cluster['created_at'] = datetime.fromisoformat(cluster['created_at'])
    
    return cluster

@api_router.post("/clusters/{cluster_id}/discover")
async def discover_cluster_hardware(cluster_id: str):
    """Rediscover cluster hardware"""
    hardware_info = await ssh_manager.discover_hardware(cluster_id)
    
    # Update in database
    await db.clusters.update_one(
        {"id": cluster_id},
        {"$set": {"hardware_info": hardware_info}}
    )
    
    return {"success": True, "hardware_info": hardware_info}

@api_router.post("/clusters/{cluster_id}/execute")
async def execute_command(execution: CommandExecution):
    """Execute command on cluster"""
    result = await ssh_manager.execute_command(execution.cluster_id, execution.command)
    return result

# AI Chat Interface
@api_router.post("/ai/chat", response_model=AIResponse)
async def ai_chat(query: AIQuery):
    """Chat with Zobu AI"""
    context = []
    
    # Use RAG if enabled
    if query.use_rag:
        context = await rag_engine.search(query.query, n_results=3)
    
    # System prompt for HPC expertise
    system_prompt = """You are ZOBU, an expert HPC (High Performance Computing) cluster management AI assistant.
You specialize in:
- HPC cluster design and optimization
- Hardware recommendations for compute clusters
- Slurm, OpenMPI, NCCL, UCX configuration
- CUDA, PyTorch, DeepSpeed setup
- Storage and networking for HPC
- Troubleshooting and performance tuning

Provide clear, technical, and actionable advice. Use only information from the provided documentation when available."""
    
    response_text = await ollama_client.generate(
        prompt=query.query,
        system_prompt=system_prompt,
        context=context if context else None
    )
    
    return AIResponse(response=response_text, sources=context)

# Document Management
@api_router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), description: str = Form("")):
    """Upload HPC documentation"""
    try:
        # Save file
        upload_dir = Path(ROOT_DIR) / "uploads"
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / file.filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Process document
        file_type = file.filename.split('.')[-1].lower()
        text_content = await document_processor.process_document(str(file_path), file_type)
        
        if not text_content:
            raise HTTPException(status_code=400, detail="Failed to process document")
        
        # Create document record
        doc = Document(
            filename=file.filename,
            file_type=file_type,
            content=text_content[:1000],  # Store preview only
            metadata={"description": description, "file_size": len(text_content)}
        )
        
        # Add to RAG
        await rag_engine.add_document(
            doc.id,
            text_content,
            {"filename": file.filename, "description": description}
        )
        
        # Save to database
        doc_dict = doc.model_dump()
        doc_dict['uploaded_at'] = doc_dict['uploaded_at'].isoformat()
        await db.documents.insert_one(doc_dict)
        
        return {"success": True, "document_id": doc.id, "filename": file.filename}
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/documents", response_model=List[Document])
async def get_documents():
    """Get all documents"""
    documents = await db.documents.find({}, {"_id": 0}).to_list(1000)
    
    for doc in documents:
        if isinstance(doc.get('uploaded_at'), str):
            doc['uploaded_at'] = datetime.fromisoformat(doc['uploaded_at'])
    
    return documents

@api_router.get("/ai/analyze-hardware")
async def analyze_hardware(cluster_id: str):
    """AI-powered hardware analysis and recommendations"""
    cluster = await db.clusters.find_one({"id": cluster_id}, {"_id": 0})
    
    if not cluster or not cluster.get("hardware_info"):
        raise HTTPException(status_code=404, detail="Cluster or hardware info not found")
    
    hardware_info = cluster["hardware_info"]
    
    prompt = f"""Analyze this HPC cluster hardware and provide optimization recommendations:

CPU: {hardware_info.get('cpu', 'N/A')}
Memory: {hardware_info.get('memory', 'N/A')}
GPU: {hardware_info.get('gpu', 'N/A')}
OS: {hardware_info.get('os', 'N/A')}
Kernel: {hardware_info.get('kernel', 'N/A')}
Disk: {hardware_info.get('disk', 'N/A')}

Provide:
1. Overall assessment
2. Recommended HPC software stack
3. Optimization suggestions
4. Potential bottlenecks
"""
    
    response = await ollama_client.generate(prompt, system_prompt="You are an HPC hardware expert.")
    
    return {"analysis": response, "hardware_info": hardware_info}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup: MongoDB belgelerini RAG ile senkronize et
# @app.on_event("startup")  # Kapalı
# async def startup_sync_documents():
    #     """MongoDB belgelerini RAG ile başlangıçta senkronize et"""
    #     try:
    #         docs_in_db = await db.documents.count_documents({})
    #         rag_stats = await rag_engine.get_stats()
    #         rag_count = rag_stats.get("total_chunks", 0)
        
    #         logger.info(f"Startup: MongoDB={docs_in_db} docs, RAG={rag_count} chunks")
        
        # Eğer RAG boş ve MongoDB'de belge varsa tekrar senkronize et
    #         if docs_in_db > 0 and rag_count == 0:
    #             logger.info("RAG boş, MongoDB'den yeniden senkronizasyon yapılıyor...")
    #             documents = await db.documents.find({}, {"_id": 0}).to_list(1000)
            
    #             upload_dir = Path(ROOT_DIR) / "uploads"
    #             for doc in documents:
    #                 doc_id = doc.get("id")
    #                 filename = doc.get("filename")
    #                 file_path = upload_dir / filename
                
    #                 if file_path.exists():
    #                     try:
    #                         async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
    #                             content_text = await f.read()
                        
    #                         await rag_engine.add_document(
    #                             doc_id,
    #                             content_text,
    #                             {"filename": filename, "description": doc.get("metadata", {}).get("description", "")}
    #                         )
    #                         logger.info(f"Yeniden senkronize edildi: {filename}")
    #                     except Exception as e:
    #                         logger.warning(f"{filename} için yeniden senkronizasyon başarısız: {e}")
            
    #             logger.info("Yeniden senkronizasyon tamamlandı!")
    #     except Exception as e:
    #         logger.error(f"Startup sync hatası: {e}")


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
