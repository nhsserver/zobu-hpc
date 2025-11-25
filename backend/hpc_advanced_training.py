#!/usr/bin/env python3
"""
ZOBU - İleri Seviye HPC Eğitim Dokümanı Yükleyici
Containers, Storage, Network, Automation, Profiling
"""

import requests
import time
from pathlib import Path
from bs4 import BeautifulSoup

# İleri Seviye HPC Dokümanları
ADVANCED_HPC_DOCS = {
    # Singularity/Apptainer - HPC Containers
    "Containers": [
        "https://apptainer.org/docs/user/latest/quick_start.html",
        "https://apptainer.org/docs/user/latest/build_a_container.html",
        "https://apptainer.org/docs/user/latest/mpi.html",
        "https://apptainer.org/docs/user/latest/gpu.html",
    ],
    
    # Lustre - HPC Storage
    "Storage": [
        "https://wiki.lustre.org/Main_Page",
        "https://doc.lustre.org/lustre_manual.xhtml",
    ],
    
    # Horovod - Distributed Training
    "Horovod": [
        "https://horovod.readthedocs.io/en/stable/summary_include.html",
        "https://horovod.readthedocs.io/en/stable/pytorch.html",
        "https://horovod.readthedocs.io/en/stable/running_include.html",
    ],
    
    # Ansible - Automation
    "Automation": [
        "https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html",
        "https://docs.ansible.com/ansible/latest/getting_started/get_started_playbook.html",
        "https://docs.ansible.com/ansible/latest/getting_started/get_started_inventory.html",
    ],
    
    # InfiniBand/RDMA/UCX
    "Network": [
        "https://openucx.org/documentation/",
    ],
    
    # Ray - Distributed Computing
    "Ray": [
        "https://docs.ray.io/en/latest/ray-overview/index.html",
        "https://docs.ray.io/en/latest/cluster/getting-started.html",
        "https://docs.ray.io/en/latest/train/train.html",
    ],
    
    # JAX - High-Performance ML
    "JAX": [
        "https://jax.readthedocs.io/en/latest/quickstart.html",
        "https://jax.readthedocs.io/en/latest/jax-101/index.html",
    ],
}

def download_and_save(url: str, output_dir: Path, category: str):
    """HTML'i indir ve text olarak kaydet"""
    print(f"📥 [{category}] İndiriliyor: {url}")
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # HTML'den text çıkar
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Script ve style taglerini kaldır
        for script in soup(["script", "style", "nav", "footer", "aside"]):
            script.decompose()
        
        text = soup.get_text()
        
        # Dosya adı
        safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_')
        filename = f"{category}_{safe_url[:80]}.txt"
        filepath = output_dir / filename
        
        # Kaydet
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Category: {category}\n")
            f.write(f"Source: {url}\n\n")
            f.write(text)
        
        print(f"✅ Kaydedildi: {filename}")
        return filepath
        
    except Exception as e:
        print(f"❌ Hata: {url} - {e}")
        return None

def upload_to_zobu(file_path: Path, category: str, zobu_url: str = "http://localhost:9628"):
    """Dosyayı ZOBU'ya yükle"""
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'text/plain')}
            data = {'description': f'HPC {category} - {file_path.stem}'}
            
            response = requests.post(
                f"{zobu_url}/api/documents/upload",
                files=files,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ ZOBU'ya yüklendi: {file_path.name}")
                return True
            else:
                print(f"❌ Yükleme hatası: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Yükleme hatası: {e}")
        return False

def main():
    """Ana fonksiyon"""
    print("🚀 ZOBU - İleri Seviye HPC Eğitim Dokümanı Yükleyici")
    print("=" * 70)
    print("📚 Konular: Containers, Storage, Network, Automation, Distributed AI")
    print("=" * 70)
    
    # Çıkış dizini
    output_dir = Path("./hpc_advanced_docs")
    output_dir.mkdir(exist_ok=True)
    
    total_docs = sum(len(urls) for urls in ADVANCED_HPC_DOCS.values())
    success_count = 0
    
    for category, urls in ADVANCED_HPC_DOCS.items():
        print(f"\n📚 {category} Kategori ({len(urls)} doküman)")
        print("-" * 70)
        
        for url in urls:
            filepath = download_and_save(url, output_dir, category)
            
            if filepath:
                if upload_to_zobu(filepath, category):
                    success_count += 1
                
                time.sleep(2)  # Rate limiting
    
    print("\n" + "=" * 70)
    print(f"✅ Tamamlandı: {success_count}/{total_docs} doküman yüklendi")
    print(f"📁 Dosyalar: {output_dir.absolute()}")
    
    # Kategori özeti
    print("\n📊 Yüklenen Kategoriler:")
    for category, urls in ADVANCED_HPC_DOCS.items():
        print(f"  • {category}: {len(urls)} doküman")
    
    # Toplam özet
    print("\n" + "=" * 70)
    print("🎓 ZOBU'NUN TOPLAM BİLGİ BANKASI:")
    print(f"  ✅ Temel HPC: 29 doküman (Slurm, MPI, CUDA, PyTorch, DeepSpeed, NCCL)")
    print(f"  ✅ İleri Seviye: {success_count} doküman (yeni eklenenler)")
    print(f"  🎯 TOPLAM: {29 + success_count} HPC DOKÜMAN")
    print("=" * 70)

if __name__ == "__main__":
    main()
