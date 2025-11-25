#!/usr/bin/env python3
"""
ZOBU - Slurm Documentation Uploader (Simplified)
HTML sayfalarını direkt text olarak ZOBU'ya yükler
"""

import requests
import time
from pathlib import Path
from bs4 import BeautifulSoup

# Önemli Slurm dokümantasyon sayfaları
SLURM_DOCS = [
    "https://slurm.schedmd.com/quickstart.html",
    "https://slurm.schedmd.com/quickstart_admin.html",
    "https://slurm.schedmd.com/slurm.conf.html",
    "https://slurm.schedmd.com/sbatch.html",
    "https://slurm.schedmd.com/srun.html",
    "https://slurm.schedmd.com/squeue.html",
    "https://slurm.schedmd.com/sinfo.html",
    "https://slurm.schedmd.com/scontrol.html",
    "https://slurm.schedmd.com/sacct.html",
    "https://slurm.schedmd.com/job_array.html",
    "https://slurm.schedmd.com/gres.html",
    "https://slurm.schedmd.com/mpi_guide.html",
]

def download_and_save_html(url: str, output_dir: Path):
    """HTML'i indir ve text olarak kaydet"""
    print(f"📥 İndiriliyor: {url}")
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # HTML'den text çıkar
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Script ve style taglerini kaldır
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        
        # Dosya adı
        filename = url.split('/')[-1].replace('.html', '.txt')
        filepath = output_dir / filename
        
        # Kaydet
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"Source: {url}\n\n")
            f.write(text)
        
        print(f"✅ Kaydedildi: {filename}")
        return filepath
        
    except Exception as e:
        print(f"❌ Hata: {url} - {e}")
        return None

def upload_to_zobu(file_path: Path, zobu_url: str = "http://localhost:9628"):
    """Dosyayı ZOBU'ya yükle"""
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f, 'text/plain')}
            data = {'description': f'Slurm Documentation - {file_path.stem}'}
            
            response = requests.post(
                f"{zobu_url}/api/documents/upload",
                files=files,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ ZOBU'ya yüklendi: {file_path.name} (ID: {result.get('document_id', 'N/A')})")
                return True
            else:
                print(f"❌ Yükleme hatası: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Yükleme hatası: {e}")
        return False

def main():
    """Ana fonksiyon"""
    print("🚀 ZOBU - Slurm Dokümantasyon Yükleyici")
    print("=" * 60)
    
    # Çıkış dizini
    output_dir = Path("./slurm_docs")
    output_dir.mkdir(exist_ok=True)
    
    success_count = 0
    
    for url in SLURM_DOCS:
        filepath = download_and_save_html(url, output_dir)
        
        if filepath:
            if upload_to_zobu(filepath):
                success_count += 1
            
            time.sleep(1)  # Rate limiting
    
    print("\n" + "=" * 60)
    print(f"✅ Tamamlandı: {success_count}/{len(SLURM_DOCS)} doküman yüklendi")
    print(f"📁 Dosyalar: {output_dir.absolute()}")

if __name__ == "__main__":
    main()
