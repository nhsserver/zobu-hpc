#!/usr/bin/env python3
"""
ZOBU - Final Comprehensive Training
Monitoring, Profiling, Benchmarks, Hardware Specs
"""

import requests
import time
from pathlib import Path
from bs4 import BeautifulSoup

# Final HPC + Hardware Training Docs
FINAL_TRAINING_DOCS = {
    # Monitoring
    "Monitoring": [
        "https://documentation.suse.com/sle-hpc/15-SP7/html/hpc-guide/cha-monitoring.html",
        "https://grafana.com/docs/grafana/latest/getting-started/get-started-grafana-prometheus/",
        "https://prometheus.io/docs/introduction/overview/",
    ],
    
    # NVIDIA Profiling
    "Profiling": [
        "https://docs.nvidia.com/nsight-compute/NsightCompute/index.html",
        "https://docs.nvidia.com/nsight-systems/UserGuide/index.html",
    ],
    
    # Benchmarks
    "Benchmarks": [
        "https://www.top500.org/project/linpack/",
        "https://mlcommons.org/benchmarks/",
    ],
    
    # CPU Architecture
    "CPU_Architecture": [
        "https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html",
    ],
    
    # GPU Architecture  
    "GPU_Architecture": [
        "https://www.nvidia.com/en-us/data-center/technologies/hopper-architecture/",
        "https://www.nvidia.com/en-us/geforce/ada-lovelace-architecture/",
        "https://www.nvidia.com/en-us/data-center/technologies/blackwell-architecture/",
    ],
    
    # PCIe & Motherboard
    "Hardware_Interconnect": [
        "https://pcisig.com/specifications/pciexpress/",
    ],
    
    # Compilers
    "Compilers": [
        "https://gcc.gnu.org/onlinedocs/",
    ],
    
    # Math Libraries
    "Math_Libraries": [
        "https://www.intel.com/content/www/us/en/developer/tools/oneapi/onemkl.html",
    ],
}

def download_and_save(url: str, output_dir: Path, category: str):
    """HTML'i indir ve text olarak kaydet"""
    print(f"📥 [{category}] İndiriliyor: {url}")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=30, headers=headers)
        response.raise_for_status()
        
        # HTML'den text çıkar
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Gereksiz tagları kaldır
        for script in soup(["script", "style", "nav", "footer", "aside", "header"]):
            script.decompose()
        
        text = soup.get_text()
        
        # Dosya adı
        safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_').replace(':', '_')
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
            data = {'description': f'{category} Documentation - {file_path.stem}'}
            
            response = requests.post(
                f"{zobu_url}/api/documents/upload",
                files=files,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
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
    print("=" * 80)
    print("🎓 ZOBU - FINAL COMPREHENSIVE TRAINING")
    print("=" * 80)
    print("📚 Konu: Monitoring, Profiling, Benchmarks, CPU/GPU Architecture, Hardware")
    print("=" * 80)
    
    # Çıkış dizini
    output_dir = Path("./zobu_final_training")
    output_dir.mkdir(exist_ok=True)
    
    total_docs = sum(len(urls) for urls in FINAL_TRAINING_DOCS.values())
    success_count = 0
    
    for category, urls in FINAL_TRAINING_DOCS.items():
        print(f"\n📚 {category.replace('_', ' ')} ({len(urls)} doküman)")
        print("-" * 80)
        
        for url in urls:
            filepath = download_and_save(url, output_dir, category)
            
            if filepath:
                if upload_to_zobu(filepath, category):
                    success_count += 1
                
                time.sleep(2)
    
    print("\n" + "=" * 80)
    print(f"✅ Final Training Tamamlandı: {success_count}/{total_docs} doküman")
    print(f"📁 Dosyalar: {output_dir.absolute()}")
    
    # Kategori özeti
    print("\n📊 Yüklenen Kategoriler:")
    for category, urls in FINAL_TRAINING_DOCS.items():
        print(f"  • {category.replace('_', ' ')}: {len(urls)} doküman")
    
    # GRAND TOTAL
    print("\n" + "=" * 80)
    print("🏆 ZOBU'NUN TOPLAM BİLGİ BANKASI (GRAND TOTAL):")
    print("=" * 80)
    print("  📚 Temel HPC: 29 doküman")
    print("     • Slurm (12), OpenMPI (6), CUDA (2), NCCL (2)")
    print("     • PyTorch (4), DeepSpeed (3)")
    print("")
    print("  📚 İleri HPC: 17 doküman")
    print("     • Containers (4), Storage (2), Horovod (3)")
    print("     • Automation (3), Ray (3), JAX (2)")
    print("")
    print(f"  📚 Final Training: {success_count} doküman")
    print("     • Monitoring, Profiling, Benchmarks")
    print("     • CPU/GPU Architecture, Hardware Specs")
    print("")
    print(f"  🎯 GRAND TOTAL: {46 + success_count} PROFESSIONAL HPC DOCUMENTS!")
    print("=" * 80)
    print("")
    print("🎓 ZOBU artık dünya çapında HPC + Hardware uzmanı! 🚀")
    print("=" * 80)

if __name__ == "__main__":
    main()
