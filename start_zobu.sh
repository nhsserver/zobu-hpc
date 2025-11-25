#!/bin/bash
echo "🚀 ZOBU Başlatılıyor..."
echo "================================"

# MongoDB başlat
echo "📦 MongoDB başlatılıyor..."
sudo systemctl start mongod
sleep 2

# Ollama başlat
echo "🧠 Ollama AI başlatılıyor..."
if ! pgrep -x "ollama" > /dev/null; then
    nohup ollama serve > /tmp/ollama.log 2>&1 &
    sleep 3
fi

# Backend başlat
echo "⚙️  Backend başlatılıyor..."
cd ~/zobu-full/backend/
source venv/bin/activate

# Port temizle
fuser -k 9628/tcp 2>/dev/null

# Backend'i arka planda başlat
nohup uvicorn server:app --host 0.0.0.0 --port 9628 > /tmp/zobu_backend.log 2>&1 &
sleep 5

echo "================================"
echo "✅ ZOBU Başlatıldı!"
echo ""
echo "📊 Durum Kontrolü:"
curl -s http://localhost:9628/api/health 2>/dev/null | python3 -m json.tool || echo "Backend henüz hazır değil, 5 saniye daha bekleyin..."

echo ""
echo "🌐 Erişim:"
echo "   Frontend: yarn start (~/zobu-full/frontend/)"
echo "   Backend: http://localhost:9628"
echo "   API Docs: http://localhost:9628/docs"
