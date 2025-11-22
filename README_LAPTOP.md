# ZOBU - Laptop (Local) Kurulum Kılavuzu

## 🎯 Gereksinimler

- **OS**: Ubuntu 22.04 (WSL veya Native)
- **Python**: 3.10+
- **Node.js**: 16+
- **MongoDB**: 4.4+
- **Ollama**: Latest (llama3.1:8b modeli)
- **RAM**: 16GB+ (önerilen: 32GB+)
- **GPU**: NVIDIA GPU (önerilen: RTX A5000 veya üzeri)

---

## 🚀 Hızlı Kurulum

### 1. Repository'yi Clone Edin

```bash
git clone <REPO_URL>
cd zobu
```

### 2. Backend Kurulumu

```bash
cd backend

# Python sanal ortamı oluştur
python3 -m venv venv
source venv/bin/activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# .env dosyasını oluştur
cp .env.example .env

# MongoDB'nin çalıştığından emin olun
sudo systemctl start mongodb
# veya
mongod --fork --logpath /tmp/mongodb.log --dbpath ~/mongodb_data

# Backend'i başlat
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### 3. Frontend Kurulumu (Yeni Terminal)

```bash
cd frontend

# Bağımlılıkları yükle
yarn install

# .env dosyasını oluştur
cp .env.example .env

# Frontend'i başlat
yarn start
```

### 4. Ollama Kurulumu (Eğer yoksa)

```bash
# Ollama'yı yükle
curl -fsSL https://ollama.com/install.sh | sh

# Ollama servisini başlat
ollama serve &

# Llama 3.1 8B modelini indir
ollama pull llama3.1:8b
```

---

## ✅ Test

1. **Backend**: http://localhost:8001/api/health
2. **Frontend**: http://localhost:3000
3. **API Docs**: http://localhost:8001/docs

---

## 🎮 Kullanım

### AI Chat
1. http://localhost:3000/chat adresine gidin
2. ZOBU ile HPC konusunda konuşun

### Cluster Yönetimi
1. http://localhost:3000/clusters adresine gidin
2. SSH bilgileri ile cluster ekleyin

### Doküman Yükleme
1. http://localhost:3000/documents adresine gidin
2. HPC dokümanlarınızı yükleyin (PDF, TXT, MD)
3. AI bu dokümanlardan öğrenecek

---

## 🐛 Sorun Giderme

### Ollama Bağlanamıyor
```bash
# Ollama durumunu kontrol et
ps aux | grep ollama

# Yeniden başlat
pkill ollama
ollama serve &
```

### MongoDB Hatası
```bash
# MongoDB durumunu kontrol et
sudo systemctl status mongodb

# Yeniden başlat
sudo systemctl restart mongodb
```

### Port Kullanımda
```bash
# Port 8001'i kontrol et
sudo lsof -i :8001

# Port 3000'i kontrol et
sudo lsof -i :3000
```

---

## 📚 Daha Fazla Bilgi

- **Kurulum Kılavuzu**: `ZOBU_SETUP.md`
- **Kullanım Kılavuzu**: `ZOBU_KULLANIM.md`

---

**ZOBU v1.0** - HPC AI Cluster Management System
