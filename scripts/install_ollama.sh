#!/bin/bash

# ZOBU - Ollama Kurulum Scripti
# WSL Ubuntu 22.04 için

echo "==================================="
echo "ZOBU - Ollama Kurulum Başlıyor..."
echo "==================================="

# 1. Ollama'yı İndir ve Kur
echo "[1/4] Ollama indiriliyor..."
curl -fsSL https://ollama.com/install.sh | sh

# 2. Ollama Servisini Başlat
echo "[2/4] Ollama servisi başlatılıyor..."
sudo systemctl start ollama
sudo systemctl enable ollama

# Servis durumunu kontrol et
sleep 3
if sudo systemctl is-active --quiet ollama; then
    echo "✓ Ollama servisi başarıyla başlatıldı!"
else
    echo "⚠ Ollama servisi başlatılamadı, manuel başlatılıyor..."
    nohup ollama serve > /tmp/ollama.log 2>&1 &
    sleep 3
fi

# 3. Llama 3.1 8B Modelini İndir
echo "[3/4] Llama 3.1 8B modeli indiriliyor (bu biraz zaman alabilir)..."
ollama pull llama3.1:8b

# 4. Test Et
echo "[4/4] Ollama test ediliyor..."
if ollama list | grep -q "llama3.1:8b"; then
    echo "✓ Llama 3.1 8B modeli başarıyla indirildi!"
else
    echo "✗ Model indirilemedi, lütfen manuel olarak 'ollama pull llama3.1:8b' komutunu çalıştırın"
    exit 1
fi

# Test sorgusu
echo ""
echo "Test sorgusu gönderiliyor..."
ollama run llama3.1:8b "What is HPC in one sentence?" --verbose false

echo ""
echo "==================================="
echo "✓ ZOBU - Ollama Kurulumu Tamamlandı!"
echo "==================================="
echo ""
echo "Ollama durumu:"
sudo systemctl status ollama --no-pager || echo "Servis olarak çalışmıyor, arka planda çalışıyor"
echo ""
echo "Yüklü modeller:"
ollama list
echo ""
echo "Ollama API: http://localhost:11434"
echo ""
