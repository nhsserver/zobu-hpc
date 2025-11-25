"""
ZOBU - Donanım Keşif Modülü
"""
import re
import logging
from typing import Dict, List, Optional, Tuple
from models import HardwareInfo, Node
from ssh_manager import SSHManager

logger = logging.getLogger(__name__)


class HardwareDiscovery:
    """Node'ların donanım bilgilerini keşfeder"""
    
    def __init__(self, ssh_manager: SSHManager):
        self.ssh = ssh_manager
    
    def discover_all(self) -> HardwareInfo:
        """Tüm donanım bilgilerini topla"""
        hw_info = HardwareInfo()
        
        cpu_info = self._get_cpu_info()
        hw_info.cpu_model = cpu_info.get("model")
        hw_info.cpu_cores = cpu_info.get("cores")
        hw_info.cpu_threads = cpu_info.get("threads")
        hw_info.cpu_usage = cpu_info.get("usage")
        
        ram_info = self._get_ram_info()
        hw_info.ram_total_gb = ram_info.get("total_gb")
        hw_info.ram_free_gb = ram_info.get("free_gb")
        hw_info.ram_used_gb = ram_info.get("used_gb")
        hw_info.ram_usage_percent = ram_info.get("usage_percent")
        
        gpu_info = self._get_gpu_info()
        hw_info.gpu_count = gpu_info.get("count", 0)
        hw_info.gpu_models = gpu_info.get("models", [])
        hw_info.gpu_vram_total_gb = gpu_info.get("vram_total_gb", [])
        hw_info.gpu_usage_percent = gpu_info.get("usage_percent", [])
        
        disk_info = self._get_disk_info()
        hw_info.disk_total_gb = disk_info.get("total_gb")
        hw_info.disk_free_gb = disk_info.get("free_gb")
        hw_info.disk_used_gb = disk_info.get("used_gb")
        hw_info.disk_usage_percent = disk_info.get("usage_percent")
        
        hw_info.network_interfaces = self._get_network_interfaces()
        
        return hw_info
    
    def _get_cpu_info(self) -> Dict:
        """CPU bilgilerini al"""
        try:
            exit_code, stdout, _ = self.ssh.execute_command(
                "lscpu | grep 'Model name' | cut -d ':' -f2 | xargs"
            )
            cpu_model = stdout.strip() if exit_code == 0 else "Unknown"
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "lscpu | grep '^CPU(s):' | awk '{print $2}'"
            )
            cpu_threads = int(stdout.strip()) if exit_code == 0 and stdout.strip().isdigit() else None
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "lscpu | grep 'Core(s) per socket' | awk '{print $4}'"
            )
            cores_per_socket = int(stdout.strip()) if exit_code == 0 and stdout.strip().isdigit() else 1
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "lscpu | grep 'Socket(s)' | awk '{print $2}'"
            )
            sockets = int(stdout.strip()) if exit_code == 0 and stdout.strip().isdigit() else 1
            
            cpu_cores = cores_per_socket * sockets
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "top -bn1 | grep 'Cpu(s)' | awk '{print $2}' | cut -d'%' -f1"
            )
            cpu_usage = float(stdout.strip()) if exit_code == 0 and stdout.strip() else None
            
            return {
                "model": cpu_model,
                "cores": cpu_cores,
                "threads": cpu_threads,
                "usage": cpu_usage
            }
        except Exception as e:
            logger.error(f"CPU bilgisi alınamadı: {e}")
            return {}
    
    def _get_ram_info(self) -> Dict:
        """RAM bilgilerini al"""
        try:
            exit_code, stdout, _ = self.ssh.execute_command(
                "free -g | grep Mem | awk '{print $2,$3,$4}'"
            )
            
            if exit_code == 0 and stdout.strip():
                parts = stdout.strip().split()
                total_gb = float(parts[0])
                used_gb = float(parts[1])
                free_gb = float(parts[2])
                usage_percent = (used_gb / total_gb * 100) if total_gb > 0 else 0
                
                return {
                    "total_gb": total_gb,
                    "used_gb": used_gb,
                    "free_gb": free_gb,
                    "usage_percent": round(usage_percent, 2)
                }
        except Exception as e:
            logger.error(f"RAM bilgisi alınamadı: {e}")
        
        return {}
    
    def _get_gpu_info(self) -> Dict:
        """GPU bilgilerini al (NVIDIA)"""
        try:
            exit_code, _, _ = self.ssh.execute_command("which nvidia-smi")
            if exit_code != 0:
                logger.info("nvidia-smi bulunamadı, GPU yok")
                return {"count": 0, "models": [], "vram_total_gb": [], "usage_percent": []}
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "nvidia-smi --query-gpu=count --format=csv,noheader | head -1"
            )
            gpu_count = int(stdout.strip()) if exit_code == 0 and stdout.strip().isdigit() else 0
            
            if gpu_count == 0:
                return {"count": 0, "models": [], "vram_total_gb": [], "usage_percent": []}
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "nvidia-smi --query-gpu=name --format=csv,noheader"
            )
            gpu_models = [line.strip() for line in stdout.strip().split('\n')] if exit_code == 0 else []
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits"
            )
            vram_mb = [float(line.strip()) for line in stdout.strip().split('\n')] if exit_code == 0 else []
            vram_gb = [round(mb / 1024, 2) for mb in vram_mb]
            
            exit_code, stdout, _ = self.ssh.execute_command(
                "nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits"
            )
            gpu_usage = [float(line.strip()) for line in stdout.strip().split('\n')] if exit_code == 0 else []
            
            return {
                "count": gpu_count,
                "models": gpu_models,
                "vram_total_gb": vram_gb,
                "usage_percent": gpu_usage
            }
        except Exception as e:
            logger.error(f"GPU bilgisi alınamadı: {e}")
            return {"count": 0, "models": [], "vram_total_gb": [], "usage_percent": []}
    
    def _get_disk_info(self) -> Dict:
        """Disk bilgilerini al (root partition)"""
        try:
            exit_code, stdout, _ = self.ssh.execute_command(
                "df -BG / | tail -1 | awk '{print $2,$3,$4,$5}'"
            )
            
            if exit_code == 0 and stdout.strip():
                parts = stdout.strip().split()
                total_gb = float(parts[0].replace('G', ''))
                used_gb = float(parts[1].replace('G', ''))
                free_gb = float(parts[2].replace('G', ''))
                usage_percent = float(parts[3].replace('%', ''))
                
                return {
                    "total_gb": total_gb,
                    "used_gb": used_gb,
                    "free_gb": free_gb,
                    "usage_percent": usage_percent
                }
        except Exception as e:
            logger.error(f"Disk bilgisi alınamadı: {e}")
        
        return {}
    
    def _get_network_interfaces(self) -> List[str]:
        """Network interface'leri al"""
        try:
            exit_code, stdout, _ = self.ssh.execute_command(
                "ip -o link show | awk -F': ' '{print $2}' | grep -v lo"
            )
            
            if exit_code == 0 and stdout.strip():
                return [line.strip() for line in stdout.strip().split('\n')]
        except Exception as e:
            logger.error(f"Network bilgisi alınamadı: {e}")
        
        return []
    
    def get_os_info(self) -> Dict:
        """İşletim sistemi bilgilerini al"""
        try:
            exit_code, stdout, _ = self.ssh.execute_command(
                "cat /etc/os-release | grep '^PRETTY_NAME=' | cut -d'\"' -f2"
            )
            os_name = stdout.strip() if exit_code == 0 else "Unknown"
            
            exit_code, stdout, _ = self.ssh.execute_command("uname -r")
            kernel_version = stdout.strip() if exit_code == 0 else "Unknown"
            
            exit_code, stdout, _ = self.ssh.execute_command("uptime -p")
            uptime = stdout.strip() if exit_code == 0 else "Unknown"
            
            return {
                "os_name": os_name,
                "kernel_version": kernel_version,
                "uptime": uptime
            }
        except Exception as e:
            logger.error(f"OS bilgisi alınamadı: {e}")
            return {}


def discover_nodes_on_network(
    ssh_manager: SSHManager,
    network_range: str = "192.168.1.0/24"
) -> List[Tuple[str, str]]:
    """Ağdaki aktif node'ları keşfet"""
    try:
        exit_code, stdout, _ = ssh_manager.execute_command(
            f"nmap -sn {network_range} | grep 'Nmap scan report' | awk '{{print $5}}'"
        )
        
        if exit_code != 0:
            logger.warning("nmap bulunamadı, basit ping taraması yapılıyor")
            base_ip = network_range.split('/')[0].rsplit('.', 1)[0]
            active_ips = []
            
            for i in range(1, 255):
                ip = f"{base_ip}.{i}"
                exit_code, _, _ = ssh_manager.execute_command(
                    f"ping -c 1 -W 1 {ip} > /dev/null 2>&1 && echo {ip}",
                    timeout=2
                )
                if exit_code == 0:
                    active_ips.append((ip, f"node-{ip.split('.')[-1]}"))
            
            return active_ips
        
        ips = [line.strip() for line in stdout.strip().split('\n') if line.strip()]
        
        nodes = []
        for ip in ips:
            exit_code, stdout, _ = ssh_manager.execute_command(
                f"host {ip} | awk '{{print $NF}}' | sed 's/\\.$//'",
                timeout=5
            )
            hostname = stdout.strip() if exit_code == 0 and stdout.strip() else f"node-{ip.split('.')[-1]}"
            nodes.append((ip, hostname))
        
        return nodes
        
    except Exception as e:
        logger.error(f"Node discovery hatası: {e}")
        return []
