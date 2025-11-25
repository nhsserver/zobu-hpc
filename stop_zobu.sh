#!/bin/bash

echo "🛑 ZOBU Durduruluyor..."

# Backend durdur
pkill -f "uvicorn server:app"

# Frontend durdur
pkill -f "react-scripts start"
pkill -f "node.*react-scripts"

# Ollama durdur (opsiyonel)
# pkill -f "ollama serve"

# MongoDB durdur (opsiyonel)
# sudo mongod --shutdown

echo "✓ ZOBU durduruldu!"
