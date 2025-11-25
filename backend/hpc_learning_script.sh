#!/bin/bash

# ZOBU HPC Learning Script
# Bu script HPC kaynaklarını indirir ve ZOBU'ya yükler

BACKEND_URL="http://localhost:9628"
DOWNLOAD_DIR="$HOME/zobu-full/backend/hpc_resources"
mkdir -p "$DOWNLOAD_DIR"

echo "🚀 ZOBU HPC Öğrenme Scripti Başlatılıyor..."
echo "=========================================="

# Yardımcı fonksiyon: PDF indir ve yükle
upload_pdf() {
    local url="$1"
    local description="$2"
    local filename=$(basename "$url")
    
    echo "📥 İndiriliyor: $filename"
    wget -q -P "$DOWNLOAD_DIR" "$url" || curl -s -o "$DOWNLOAD_DIR/$filename" "$url"
    
    if [ -f "$DOWNLOAD_DIR/$filename" ]; then
        echo "📤 ZOBU'ya yükleniyor: $filename"
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/$filename" \
            -F "description=$description" \
            -s | jq -r '.filename // "Hata"'
        echo "✅ Tamamlandı: $filename"
    else
        echo "❌ İndirilemedi: $filename"
    fi
    echo ""
}

# Yardımcı fonksiyon: HTML'i text'e çevirip yükle
upload_html() {
    local url="$1"
    local description="$2"
    local filename=$(echo "$url" | md5sum | cut -d' ' -f1).txt
    
    echo "📥 HTML alınıyor: $url"
    curl -s "$url" | lynx -dump -stdin > "$DOWNLOAD_DIR/$filename" 2>/dev/null || \
    curl -s "$url" > "$DOWNLOAD_DIR/$filename"
    
    if [ -s "$DOWNLOAD_DIR/$filename" ]; then
        echo "📤 ZOBU'ya yükleniyor: $filename"
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/$filename" \
            -F "description=$description" \
            -s | jq -r '.filename // "Hata"'
        echo "✅ Tamamlandı"
    else
        echo "❌ Alınamadı: $url"
    fi
    echo ""
}

echo ""
echo "📘 1. Temel Mimari Kaynakları"
echo "================================"
upload_pdf "https://blog.rwth-aachen.de/itc-events/files/2025/02/01_TC_HPC_Architecture_Basics.pdf" "HPC Architecture - RWTH Aachen temel mimari"

echo ""
echo "🖥️ 2. Donanım Kaynakları"
echo "================================"
upload_pdf "https://archive.org/download/0-619-03433-5-12/Server%2B%20Guide%20to%20Advanced%20Hardware%20Support/0-619-06202-9_03ch.pdf" "Server Guide - Advanced Hardware Support"
upload_html "https://www.linkedin.com/pulse/understanding-server-motherboards-types-key-components-aqeel-anwar-4juvf" "Understanding Server Motherboards - LinkedIn Article"
upload_html "https://gpuservercase.com/blog/qualities-of-a-good-server-motherboard/" "Qualities of Good Server Motherboard"

echo ""
echo "⚙️ 3. İşlemci Kaynakları"
echo "================================"
upload_pdf "https://www.intel.com/content/dam/www/public/us/en/documents/presentation/hpc-clusters-best-practices-performance-study.pdf" "Intel HPC Clusters - Best Practices"
upload_pdf "https://arxiv.org/pdf/2504.03632" "Aurora Supercomputer Performance Analysis"
upload_pdf "https://altair.com/docs/default-source/resource-library/hpcwire-altair-ms-intel-white-paper.pdf?sfvrsn=1569b4e6_4" "Altair HPC Optimization Techniques"

echo ""
echo "🎮 4. Gaming PC to HPC"
echo "================================"
upload_pdf "https://arxiv.org/pdf/2006.15715" "Building GPU Cluster from Gaming PCs"
upload_pdf "https://arxiv.org/pdf/1709.09745" "Cluster Computing with Commodity Hardware"
upload_pdf "https://arxiv.org/pdf/1905.06754" "Volunteer Computing and Heterogeneous HPC"

echo ""
echo "🎨 5. GPU Optimizasyon"
echo "================================"
upload_pdf "https://www.osti.gov/servlets/purl/1185857" "Understanding GPU Errors on HPC Systems"
upload_pdf "https://www.christian-engelmann.info/publications/nie18machine.pdf" "ML Models for GPU Error Prediction"
upload_pdf "https://mxz297.github.io/files/TPDS21.pdf" "Automated Tuning of GPU Code"
upload_pdf "https://www.ks.uiuc.edu/Research/gpu/files/S8718-Robert-Knight-John-Stone.pdf" "Optimizing HPC with NVIDIA Nsight"
upload_pdf "https://arxiv.org/pdf/2405.01420" "GROMACS on AMD GPU with SYCL"

echo ""
echo "📦 6. Kurulum ve Süper Bilgisayarlar"
echo "================================"
upload_pdf "https://www.panasas.com/wp-content/uploads/2023/05/Panasas-NVIDIA-HPC-Reference-Architecture.pdf" "Panasas-NVIDIA HPC Reference Architecture"

echo ""
echo "=========================================="
echo "✅ ZOBU HPC Öğrenme Tamamlandı!"
echo ""
echo "📊 İstatistikler:"
curl -s "$BACKEND_URL/api/health" | jq .
echo ""
echo "🌐 ZOBU'ya erişin: http://localhost:3000"

