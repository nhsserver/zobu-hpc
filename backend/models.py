"""
ZOBU - Cluster ve Node Modelleri
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime, timezone
import uuid


class SSHCredential(BaseModel):
    """SSH Bağlantı Bilgileri"""
    username: str
    password: Optional[str] = None
    ssh_key_path: Optional[str] = None
    ssh_key_content: Optional[str] = None
    port: int = 22


class HardwareInfo(BaseModel):
    """Donanım Bilgileri"""
    cpu_model: Optional[str] = None
    cpu_cores: Optional[int] = None
    cpu_threads: Optional[int] = None
    cpu_usage: Optional[float] = None
    
    ram_total_gb: Optional[float] = None
    ram_free_gb: Optional[float] = None
    ram_used_gb: Optional[float] = None
    ram_usage_percent: Optional[float] = None
    
    gpu_count: Optional[int] = 0
    gpu_models: Optional[List[str]] = []
    gpu_vram_total_gb: Optional[List[float]] = []
    gpu_usage_percent: Optional[List[float]] = []
    
    disk_total_gb: Optional[float] = None
    disk_free_gb: Optional[float] = None
    disk_used_gb: Optional[float] = None
    disk_usage_percent: Optional[float] = None
    
    network_interfaces: Optional[List[str]] = []
    
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Node(BaseModel):
    """Cluster Node"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    cluster_id: str
    hostname: str
    ip_address: str
    status: str = "unknown"
    hardware: Optional[HardwareInfo] = None
    os_info: Optional[Dict] = None
    installed_packages: Optional[List[str]] = []
    last_seen: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Cluster(BaseModel):
    """HPC Cluster"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    management_node_ip: str
    ssh_credentials: SSHCredential
    
    total_nodes: int = 0
    online_nodes: int = 0
    offline_nodes: int = 0
    
    scheduler_type: Optional[str] = None
    
    status: str = "active"
    last_health_check: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ClusterCreate(BaseModel):
    """Cluster oluşturma için input"""
    name: str
    description: Optional[str] = None
    management_node_ip: str
    ssh_username: str
    ssh_password: Optional[str] = None
    ssh_key_path: Optional[str] = None
    ssh_key_content: Optional[str] = None
    ssh_port: int = 22


class ClusterUpdate(BaseModel):
    """Cluster güncelleme için input"""
    name: Optional[str] = None
    description: Optional[str] = None
    management_node_ip: Optional[str] = None
    ssh_username: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_key_path: Optional[str] = None
    ssh_key_content: Optional[str] = None
    ssh_port: Optional[int] = None


class NodeDiscoveryResult(BaseModel):
    """Node discovery sonuçları"""
    cluster_id: str
    discovered_nodes: int
    nodes: List[Node]
    errors: List[str] = []
    discovery_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
