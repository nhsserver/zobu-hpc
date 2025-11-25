from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)

def get_cluster_router(db):
    """Create cluster management router"""
    router = APIRouter(prefix="/api/clusters", tags=["clusters"])

    # Pydantic Models
    class ClusterNode(BaseModel):
        hostname: str
        ip_address: str
        cpu_cores: int
        ram_gb: int
        gpu_count: int = 0
        gpu_model: Optional[str] = None
        status: str = "active"

    class Cluster(BaseModel):
        model_config = ConfigDict(extra="ignore")
        id: str = Field(default_factory=lambda: str(uuid.uuid4()))
        name: str
        description: Optional[str] = ""
        nodes: List[ClusterNode] = []
        hardware_info: Dict = {}
        created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
        updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class ClusterCreate(BaseModel):
        name: str
        description: Optional[str] = ""
        nodes: List[ClusterNode] = []
        hardware_info: Dict = {}

    # Routes
    @router.post("/", response_model=Cluster)
    async def create_cluster(cluster_data: ClusterCreate):
        """Create a new HPC cluster"""
        try:
            cluster = Cluster(**cluster_data.model_dump())
            cluster_dict = cluster.model_dump()
            cluster_dict['created_at'] = cluster_dict['created_at'].isoformat()
            cluster_dict['updated_at'] = cluster_dict['updated_at'].isoformat()
            
            await db.clusters.insert_one(cluster_dict)
            logger.info(f"Cluster created: {cluster.name}")
            return cluster
        except Exception as e:
            logger.error(f"Failed to create cluster: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @router.get("/", response_model=List[Cluster])
    async def get_clusters():
        """Get all clusters"""
        try:
            clusters = await db.clusters.find({}, {"_id": 0}).to_list(1000)
            
            for cluster in clusters:
                if isinstance(cluster.get('created_at'), str):
                    cluster['created_at'] = datetime.fromisoformat(cluster['created_at'])
                if isinstance(cluster.get('updated_at'), str):
                    cluster['updated_at'] = datetime.fromisoformat(cluster['updated_at'])
            
            return clusters
        except Exception as e:
            logger.error(f"Failed to get clusters: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @router.get("/{cluster_id}", response_model=Cluster)
    async def get_cluster(cluster_id: str):
        """Get cluster by ID"""
        try:
            cluster = await db.clusters.find_one({"id": cluster_id}, {"_id": 0})
            
            if not cluster:
                raise HTTPException(status_code=404, detail="Cluster not found")
            
            if isinstance(cluster.get('created_at'), str):
                cluster['created_at'] = datetime.fromisoformat(cluster['created_at'])
            if isinstance(cluster.get('updated_at'), str):
                cluster['updated_at'] = datetime.fromisoformat(cluster['updated_at'])
            
            return cluster
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get cluster: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @router.delete("/{cluster_id}")
    async def delete_cluster(cluster_id: str):
        """Delete cluster"""
        try:
            result = await db.clusters.delete_one({"id": cluster_id})
            
            if result.deleted_count == 0:
                raise HTTPException(status_code=404, detail="Cluster not found")
            
            return {"success": True, "message": "Cluster deleted"}
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete cluster: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    return router

