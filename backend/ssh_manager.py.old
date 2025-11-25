import paramiko
import asyncio
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)

class SSHManager:
    def __init__(self):
        self.connections: Dict[str, paramiko.SSHClient] = {}
    
    async def connect(self, cluster_id: str, host: str, username: str, password: Optional[str] = None, key_file: Optional[str] = None) -> bool:
        """Connect to a cluster via SSH"""
        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            if key_file:
                client.connect(host, username=username, key_filename=key_file)
            else:
                client.connect(host, username=username, password=password)
            
            self.connections[cluster_id] = client
            logger.info(f"Connected to cluster {cluster_id} at {host}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to {host}: {e}")
            return False
    
    async def execute_command(self, cluster_id: str, command: str) -> Dict:
        """Execute command on cluster"""
        if cluster_id not in self.connections:
            return {"success": False, "error": "Cluster not connected"}
        
        try:
            client = self.connections[cluster_id]
            stdin, stdout, stderr = client.exec_command(command)
            output = stdout.read().decode()
            error = stderr.read().decode()
            exit_status = stdout.channel.recv_exit_status()
            
            return {
                "success": exit_status == 0,
                "output": output,
                "error": error,
                "exit_status": exit_status
            }
        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def discover_hardware(self, cluster_id: str) -> Dict:
        """Discover cluster hardware information"""
        commands = {
            "cpu": "lscpu | grep -E 'Model name|Socket|Core|Thread'",
            "memory": "free -h",
            "gpu": "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || echo 'No GPU'",
            "os": "cat /etc/os-release | grep PRETTY_NAME",
            "kernel": "uname -r",
            "disk": "df -h /"
        }
        
        results = {}
        for key, cmd in commands.items():
            result = await self.execute_command(cluster_id, cmd)
            results[key] = result.get("output", "") if result.get("success") else "N/A"
        
        return results
    
    def disconnect(self, cluster_id: str):
        """Disconnect from cluster"""
        if cluster_id in self.connections:
            self.connections[cluster_id].close()
            del self.connections[cluster_id]
            logger.info(f"Disconnected from cluster {cluster_id}")

ssh_manager = SSHManager()