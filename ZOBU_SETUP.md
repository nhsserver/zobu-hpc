# ZOBU - HPC AI Cluster Management System
## Kurulum ve Çalıştırma Kılavuzu

### 🎯 Sistem Gereksinimleri

**Laptop Özellikleri:**
- OS: Windows WSL Ubuntu 22.04 LTS
- CPU: Intel i9-11950H
- GPU: RTX A5000 Mobile 16GB
- RAM: 128GB DDR4
- Disk: 500GB NVMe M.2

---

## 📦 1. Ollama Kurulumu (WSL Ubuntu)

### Ollama'yı İndirin ve Kurun:
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Ollama Servisini Başlatın:
```bash
# Servis olarak çalıştırma (önerilen)
sudo systemctl start ollama
sudo systemctl enable ollama

# Veya manuel başlatma
ollama serve &
```

### Llama 3.1 8B Modelini İndirin:
```bash
ollama pull llama3.1:8b
```

### Modelleri Kontrol Edin:
```bash
ollama list
```

### Test Edin:
```bash
ollama run llama3.1:8b "What is HPC?"
```

---

## 🚀 2. ZOBU Backend Kurulumu

### Gerekli Python Kütüphanelerini Yükleyin:
```bash
cd /app/backend

# Temel bağımlılıklar
pip install fastapi uvicorn motor pymongo python-dotenv pydantic

# SSH ve Cluster Yönetimi
pip install paramiko

# AI ve RAG
pip install aiohttp chromadb sentence-transformers

# Doküman İşleme
pip install PyPDF2 aiofiles

# Requirements'ı güncelleyin
pip freeze > requirements.txt
```

### Backend'i Başlatın:
```bash
# Supervisor ile (otomatik - önerilen)
sudo supervisorctl restart backend

# Veya manuel
cd /app/backend
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

---

## 🎨 3. ZOBU Frontend Kurulumu

### Gerekli Paketleri Yükleyin:
```bash
cd /app/frontend
yarn add lucide-react
```

### Frontend'i Başlatın:
```bash
# Supervisor ile (otomatik - önerilen)
sudo supervisorctl restart frontend

# Veya manuel
cd /app/frontend
yarn start
```

---

## ✅ 4. Sistem Kontrolü

### Servisleri Kontrol Edin:
```bash
sudo supervisorctl status
```

### Ollama Durumu:
```bash
curl http://localhost:11434/api/tags
```

### Backend Health Check:
```bash
curl http://localhost:8001/api/health
```

### Frontend (Tarayıcıda):
```
http://localhost:3000
```

---

## 📚 5. İlk Kullanım

### 1. Sistem Durumunu Kontrol Edin
- Ana sayfaya gidin (http://localhost:3000)
- Sistem durumu kartında Ollama'nın "Bağlı" olduğunu kontrol edin

### 2. HPC Dokümanlarını Yükleyin
- "Dokümanlar" sayfasına gidin
- PDF, TXT veya Markdown formatında HPC dokümanlarınızı yükleyin
- Sistem otomatik olarak RAG database'e ekleyecek

### 3. AI ile Konuşun
- "AI Chat" sayfasına gidin
- ZOBU'ya HPC hakkında sorular sorun
- Yüklediğiniz dokümanlardan öğrenecek

### 4. Cluster Ekleyin
- "Cluster'lar" sayfasına gidin
- "Yeni Cluster" butonuna tıklayın
- SSH bilgilerini girin
- Sistem otomatik olarak donanımı tarayacak

---

## 🔧 6. Systemd Service Kurulumu (Management Node)

### ZOBU'yu Management Node'a Yerleştirme:

```bash
# Service dosyası oluştur
sudo nano /etc/systemd/system/zobu.service
```

```ini
[Unit]
Description=ZOBU HPC AI Management System
After=network.target ollama.service

[Service]
Type=simple
User=root
WorkingDirectory=/app/backend
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
ExecStart=/usr/bin/uvicorn server:app --host 0.0.0.0 --port 8001
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Service'i Etkinleştir:
```bash
sudo systemctl daemon-reload
sudo systemctl enable zobu
sudo systemctl start zobu
sudo systemctl status zobu
```

---

## 📖 7. Önerilen HPC Dokümanları

### Resmi Kaynaklar:
1. **Slurm**: https://slurm.schedmd.com/documentation.html
2. **OpenMPI**: https://docs.open-mpi.org
3. **NVIDIA HPC SDK**: https://docs.nvidia.com/hpc-sdk
4. **NCCL**: https://docs.nvidia.com/deeplearning/nccl
5. **UCX**: https://openucx.readthedocs.io

### Akademik:
- arXiv.org - HPC optimization papers
- IEEE Xplore - HPC cluster design

---

## 🐛 8. Sorun Giderme

### Ollama Bağlanamıyor:
```bash
# Ollama durumunu kontrol et
sudo systemctl status ollama

# Logları kontrol et
journalctl -u ollama -f

# Yeniden başlat
sudo systemctl restart ollama
```

### Backend Hataları:
```bash
# Backend loglarını kontrol et
tail -f /var/log/supervisor/backend.*.log

# Manuel başlatıp hataları gör
cd /app/backend
python server.py
```

### ChromaDB Hatası:
```bash
# ChromaDB dizinini temizle
rm -rf /app/backend/chromadb_data

# Backend'i yeniden başlat
sudo supervisorctl restart backend
```

---

## 🎯 9. Sonraki Adımlar

### Faz 2: Akıllı Karar Motoru
- İş yükü optimizasyonu algoritması
- Otomatik kaynak tahsisi
- Node açma/kapatma kontrolü

### Faz 3: Fine-tuning
- LoRA adaptör eğitimi
- Özel HPC datası ile model iyileştirme

### Faz 4: ISO Deposu
- Offline paket yönetimi
- Otomatik deployment scripts

---

## 💡 İpuçları

1. **VRAM Kullanımı**: Llama 3.1 8B yaklaşık 4-5GB VRAM kullanır, geri kalan 11GB başka işler için kullanılabilir
2. **Doküman Boyutu**: Büyük PDF'leri yüklerken sayfaları bölmek daha iyi sonuç verir
3. **RAG Kalitesi**: En az 5-10 kaliteli HPC dokümanı yükleyin
4. **SSH Güvenlik**: Production'da SSH key kullanın, şifre kullanmayın

---

## 📞 Destek

Sorularınız için GitHub issues açabilir veya doğrudan iletişime geçebilirsiniz.

**ZOBU - HPC AI Management System v1.0**
