#!/bin/bash
echo "🔍 ZOBU Durum Kontrolü"
echo "================================"

# MongoDB
if sudo systemctl is-active --quiet mongod; then
    echo "✅ MongoDB: Çalışıyor"
else
    echo "❌ MongoDB: Durdu"
fi

# Ollama
if pgrep -x "ollama" > /dev/null; then
    echo "✅ Ollama: Çalışıyor"
else
    echo "❌ Ollama: Durdu"
fi

# Backend
if curl -s http://localhost:9628/api/health > /dev/null 2>&1; then
    echo "✅ Backend: Çalışıyor"
    echo ""
    echo "📊 Detaylar:"
    curl -s http://localhost:9628/api/health | python3 -m json.tool
else
    echo "❌ Backend: Durdu"
fi

echo ""
echo "================================"
