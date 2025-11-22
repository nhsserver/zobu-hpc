from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class ClusterAnalyzer:
    """Analyze cluster hardware and provide recommendations"""
    
    @staticmethod
    def analyze_hardware(hardware_info: Dict) -> Dict:
        """Analyze hardware and provide recommendations"""
        recommendations = []
        score = 0
        
        # Analyze CPU
        cpu_info = hardware_info.get('cpu', '')
        if 'Intel' in cpu_info or 'AMD' in cpu_info:
            score += 20
            recommendations.append("Good CPU for HPC workloads")
        
        # Analyze Memory
        memory = hardware_info.get('memory', '')
        if 'Gi' in memory:
            try:
                mem_gb = int(memory.split('Gi')[0].strip())
                if mem_gb >= 64:
                    score += 30
                    recommendations.append("Sufficient memory for large-scale computations")
                else:
                    recommendations.append("Consider adding more RAM for better performance")
            except:
                pass
        
        # Analyze GPU
        gpu_info = hardware_info.get('gpu', '')
        if 'NVIDIA' in gpu_info and 'No GPU' not in gpu_info:
            score += 50
            recommendations.append("GPU detected - excellent for AI/ML workloads")
        else:
            recommendations.append("No GPU detected - consider adding for AI acceleration")
        
        return {
            "score": min(score, 100),
            "recommendations": recommendations,
            "suitability": "Excellent" if score >= 80 else "Good" if score >= 50 else "Moderate"
        }
    
    @staticmethod
    def recommend_software_stack(hardware_info: Dict) -> List[str]:
        """Recommend software stack based on hardware"""
        stack = []
        
        # Base components
        stack.append("Slurm - Workload manager")
        stack.append("OpenMPI - Message passing interface")
        
        # GPU-specific
        if 'NVIDIA' in hardware_info.get('gpu', ''):
            stack.extend([
                "CUDA Toolkit - GPU computing platform",
                "NCCL - NVIDIA Collective Communications Library",
                "cuDNN - Deep neural network library",
                "PyTorch - Deep learning framework",
                "TensorFlow - Machine learning framework"
            ])
        
        # Storage and monitoring
        stack.extend([
            "Lustre or BeeGFS - Parallel file system",
            "Grafana + Prometheus - Monitoring stack",
            "Environment Modules - Software version management"
        ])
        
        return stack

cluster_analyzer = ClusterAnalyzer()