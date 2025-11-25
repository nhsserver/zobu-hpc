#!/usr/bin/env python3
"""
ZOBU - Kapsamlı HPC Eğitim Dokümanı Yükleyici
OpenMPI, CUDA, PyTorch, DeepSpeed, NCCL, Lustre dokümanlarını yükler
"""

import requests
import time
from pathlib import Path
from bs4 import BeautifulSoup

# HPC Eğitim Dokümanları
HPC_DOCS = {
    # OpenMPI
    "OpenMPI": [
        "https://www.open-mpi.org/faq/?category=running",
        "https://www.open-mpi.org/faq/?category=building",
        "https://www.open-mpi.org/faq/?category=tuning",
        "https://docs.open-mpi.org/en/v5.0.x/installing-open-mpi/quickstart.html",
        "https://docs.open-mpi.org/en/v5.0.x/launching-apps/index.html",
        "https://docs.open-mpi.org/en/v5.0.x/tuning-apps/index.html",
    ],
    
    # CUDA
    "CUDA": [
        "https://docs.nvidia.com/cuda/cuda-c-programming-guide/contents.html",
        "https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html",
    ],
    
    # PyTorch
    "PyTorch": [
        "https://pytorch.org/tutorials/beginner/dist_overview.html",
        "https://pytorch.org/tutorials/intermediate/ddp_tutorial.html",
        "https://pytorch.org/tutorials/intermediate/dist_tuto.html",
        "https://pytorch.org/docs/stable/distributed.html",
    ],
    
    # DeepSpeed
    "DeepSpeed": [
        "https://www.deepspeed.ai/getting-started/",
        "https://www.deepspeed.ai/tutorials/zero/",
        "https://www.deepspeed.ai/tutorials/pipeline/",
    ],
    
    # NCCL
    "NCCL": [
        "https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html",
        "https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/usage/operations.html",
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
        for script in soup(["script", "style", "nav", "footer"]):
            script.decompose()
        
        text = soup.get_text()
        
        # Dosya adı
        safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_')
        filename = f"{category}_{safe_url[:50]}.txt"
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
            data = {'description': f'{category} Documentation - {file_path.stem}'}
            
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
    print("🚀 ZOBU - Kapsamlı HPC Eğitim Dokümanı Yükleyici")
    print("=" * 70)
    
    # Çıkış dizini
    output_dir = Path("./hpc_training_docs")
    output_dir.mkdir(exist_ok=True)
    
    total_docs = sum(len(urls) for urls in HPC_DOCS.values())
    success_count = 0
    
    for category, urls in HPC_DOCS.items():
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
    for category, urls in HPC_DOCS.items():
        print(f"  • {category}: {len(urls)} doküman")

if __name__ == "__main__":
    main()
