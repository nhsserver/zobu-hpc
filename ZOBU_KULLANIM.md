# 🚀 ZOBU - HPC AI Cluster Yönetim Sistemi
## Hızlı Başlangıç Kılavuzu

---

## 📌 ZOBU NEDİR?

ZOBU, HPC (High Performance Computing) cluster'larınızı yapay zeka destekli olarak yöneten, optimize eden ve otomatikleştiren akıllı bir sistemdir.

### 🎯 Temel Özellikler:

1. **AI Asistan** - HPC konusunda uzman yapay zeka
2. **Cluster Yönetimi** - SSH ile cluster'lara bağlanma ve yönetme
3. **Donanım Analizi** - Otomatik donanım keşfi ve öneriler
4. **RAG Sistemi** - Kendi HPC dokümanlarınızdan öğrenen AI
5. **Türkçe Arayüz** - Tamamen Türkçe kullanıcı deneyimi

---

## 🔧 1. İLK KULLANIM

### Adım 1: Sisteme Giriş
```
http://localhost:3000
```

### Adım 2: Sistem Durumunu Kontrol Edin
Ana sayfada 3 durum kartı göreceksiniz:
- **Ollama AI**: Bağlı mı kontrol edin (yeşil olmalı)
- **RAG Dokümanları**: Kaç doküman yüklendiği
- **Veritabanı**: Bağlantı durumu

---

## 💬 2. AI İLE KONUŞMA

### AI Chat Sayfasına Gidin:
`http://localhost:3000/chat`

### Örnek Sorular:

**HPC Genel:**
```
"HPC cluster kurmak için neye ihtiyacım var?"
"Slurm nedir ve nasıl yapılandırılır?"
"NCCL ve UCX arasındaki fark nedir?"
```

**Donanım Önerileri:**
```
"128 node'lu bir AI cluster için hangi GPU'ları önerirsin?"
"InfiniBand mi Ethernet mi kullanmalıyım?"
"Paralel dosya sistemi için Lustre mi BeeGFS mi?"
```

**Sorun Giderme:**
```
"MPI job'ım çok yavaş çalışıyor, ne yapmalıyım?"
"GPU memory hatası alıyorum, nasıl optimize ederim?"
```

---

## 🖥️ 3. CLUSTER EKLEME

### Adım 1: Cluster Sayfasına Gidin
`http://localhost:3000/clusters`

### Adım 2: "Yeni Cluster" Butonuna Tıklayın

### Adım 3: Bilgileri Doldurun
```
Cluster Adı: Test Cluster
Host: 192.168.1.100 (veya domain)
Kullanıcı Adı: root
Şifre: ******
Açıklama: Test amaçlı cluster
```

### Adım 4: Ekle'ye Tıklayın
- Sistem otomatik olarak SSH bağlantısı yapacak
- Donanım bilgilerini tarayacak (CPU, RAM, GPU, OS)
- Durumu gösterecek (Bağlı/Bağlı Değil)

---

## 📚 4. HPC DOKÜMANLARI YÜKLEME

### Neden Doküman Yüklemeliyim?
ZOBU, yüklediğiniz dokümanlardan öğrenir ve size **özel bilgiler** verir!

### Adım 1: Doküman Sayfasına Gidin
`http://localhost:3000/documents`

### Adım 2: Doküman Seçin
Desteklenen formatlar:
- ✅ PDF
- ✅ TXT
- ✅ Markdown (.md)

### Adım 3: Açıklama Ekleyin (Opsiyonel)
```
"Slurm 23.02 resmi kullanım kılavuzu"
"NVIDIA A100 GPU optimizasyon dokümanı"
```

### Adım 4: Yükle ve AI'yi Eğit
- Sistem dokümanı işler
- ChromaDB'ye ekler
- AI artık bu bilgileri kullanacak!

### 📖 Önerilen Dokümanlar:

**Resmi Kaynaklar:**
1. Slurm Documentation - https://slurm.schedmd.com/documentation.html
2. OpenMPI User Guide - https://docs.open-mpi.org
3. NVIDIA HPC SDK - https://docs.nvidia.com/hpc-sdk
4. NCCL Documentation - https://docs.nvidia.com/deeplearning/nccl
5. UCX Documentation - https://openucx.readthedocs.io

**Akademik:**
- arXiv.org - "HPC cluster optimization" araması
- IEEE papers - HPC network topology

---

## 🔍 5. CLUSTER ANALİZİ

### Donanım Keşfi:
Cluster detay sayfasında "Yenile" butonuna basarak:
- CPU bilgilerini yeniden tarar
- RAM miktarını kontrol eder
- GPU'ları listeler
- OS ve kernel versiyonunu gösterir

### AI Destekli Analiz:
```bash
curl -X GET "http://localhost:8001/api/ai/analyze-hardware?cluster_id=CLUSTER_ID"
```

AI size şunları söyler:
- ✅ Donanımın genel değerlendirmesi
- ✅ Önerilen HPC yazılım stack'i
- ✅ Optimizasyon önerileri
- ✅ Olası darboğazlar

---

## 🎛️ 6. GELİŞMİŞ KULLANIM

### SSH Komut Çalıştırma (API):
```bash
curl -X POST "http://localhost:8001/api/clusters/CLUSTER_ID/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "cluster_id": "CLUSTER_ID",
    "command": "nvidia-smi"
  }'
```

### RAG Sistemi İstatistikleri:
```bash
curl http://localhost:8001/api/health
```

### Manuel AI Sorgusu (API):
```bash
curl -X POST "http://localhost:8001/api/ai/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "En iyi HPC network topology nedir?",
    "use_rag": true
  }'
```

---

## 🐛 7. SORUN GİDERME

### Ollama Bağlı Değil:
```bash
# Durumu kontrol et
sudo systemctl status ollama

# Yeniden başlat
sudo systemctl restart ollama

# Veya manuel başlat
ollama serve &
```

### Backend Hatası:
```bash
# Logları kontrol et
tail -f /var/log/supervisor/backend.err.log

# Yeniden başlat
sudo supervisorctl restart backend
```

### Model Yüklenemedi:
```bash
# Mevcut modelleri listele
ollama list

# Model yoksa indir
ollama pull llama3.1:8b
```

### ChromaDB Hatası:
```bash
# Database'i temizle
rm -rf /app/backend/chromadb_data

# Backend'i yeniden başlat
sudo supervisorctl restart backend
```

---

## 🎓 8. ÖĞRETİCİ SENARYOLAR

### Senaryo 1: Yeni Cluster Kurulumu
1. Dashboard'a girin
2. "Cluster'lar" sayfasına gidin
3. Yeni cluster ekleyin (SSH bilgileri ile)
4. Donanım otomatik taranacak
5. AI Chat'e gidin: "Bu cluster için hangi yazılımları kurmalıyım?"
6. AI size özel stack önerecek

### Senaryo 2: Performans Problemi
1. Cluster'a bağlanın
2. AI Chat'e gidin
3. "MPI job'ım çok yavaş, nedenini analiz et"
4. AI size olası nedenleri ve çözümleri verecek
5. Önerilen komutları cluster'da çalıştırın

### Senaryo 3: Doküman ile Öğrenme
1. Slurm dokümanını PDF olarak indirin
2. "Dokümanlar" sayfasından yükleyin
3. AI Chat'e: "Slurm partition nasıl oluşturulur?"
4. AI artık dokümanınızdan öğrendi ve cevap verecek!

---

## 📊 9. ZOBU'YU GELİŞTİRME

### Faz 2 (Gelecek):
- ✨ Otomatik iş yükü optimizasyonu
- ✨ Node açma/kapatma otomasyonu
- ✨ Grafana dashboard entegrasyonu
- ✨ Benchmark testleri

### Faz 3 (Gelecek):
- ✨ Fine-tuning (LoRA ile kendi modeliniz)
- ✨ Çoklu cluster yönetimi
- ✨ Alert sistemi

### Faz 4 (Gelecek):
- ✨ ISO deposu yönetimi
- ✨ Otomatik provizyon
- ✨ Systemd service (management node'a kurulum)

---

## 💡 10. İPUÇLARI

1. **Doküman Kalitesi**: En az 5-10 kaliteli HPC dokümanı yükleyin
2. **RAG Kullanımı**: AI sorularınızda `use_rag: true` kullanın
3. **SSH Güvenlik**: Production'da SSH key kullanın, şifre değil
4. **Model Seçimi**: Llama 3.1 8B, 16GB VRAM için ideal
5. **Batch İşlemler**: Çok sayıda cluster için API kullanın

---

## 📞 DESTEK

**Loglar:**
- Backend: `/var/log/supervisor/backend.err.log`
- Frontend: Tarayıcı console (F12)
- Ollama: `journalctl -u ollama -f`

**API Dokümantasyonu:**
http://localhost:8001/docs

**Health Check:**
http://localhost:8001/api/health

---

## 🎉 BAŞARILAR!

ZOBU artık hazır! HPC cluster'larınızı AI ile yönetmeye başlayın! 🚀

**Sorularınız için AI Chat'i kullanın - ZOBU her zaman yardımcı olmak için burada!** 💪
