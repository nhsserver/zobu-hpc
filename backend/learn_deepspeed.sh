#!/bin/bash

BACKEND_URL="http://localhost:9628"
DOWNLOAD_DIR="$HOME/zobu-full/backend/deepspeed_docs"
mkdir -p "$DOWNLOAD_DIR"

echo "🚀 DeepSpeed Öğrenme Başlıyor..."
echo "======================================"

scrape_page() {
    local url="$1"
    local description="$2"
    local filename=$(echo "$description" | tr ' ' '_' | tr -cd '[:alnum:]_').txt
    
    echo "📥 $description"
    wget -q -O "$DOWNLOAD_DIR/$filename" --user-agent="Mozilla/5.0" --timeout=30 "$url"
    
    if [ -s "$DOWNLOAD_DIR/$filename" ]; then
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/$filename" \
            -F "description=$description" -s -o /dev/null && echo "   ✅ Yüklendi"
    fi
    sleep 1
}

fetch_github() {
    local repo="$1"
    echo "💻 GitHub: $repo"
    wget -q -O "$DOWNLOAD_DIR/${repo}_README.md" \
        "https://raw.githubusercontent.com/microsoft/DeepSpeed/master/$repo" 2>/dev/null
    
    if [ -s "$DOWNLOAD_DIR/${repo}_README.md" ]; then
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/${repo}_README.md" \
            -F "description=DeepSpeed - $repo" -s -o /dev/null && echo "   ✅ Yüklendi"
    fi
}

echo ""
echo "📚 1. DeepSpeed Ana Dökümanları"
echo "======================================"
scrape_page "https://www.deepspeed.ai/getting-started/" "DeepSpeed_Getting_Started"
scrape_page "https://www.deepspeed.ai/tutorials/zero/" "DeepSpeed_ZeRO_Tutorial"
scrape_page "https://www.deepspeed.ai/tutorials/pipeline/" "DeepSpeed_Pipeline_Tutorial"
scrape_page "https://www.deepspeed.ai/tutorials/megatron/" "DeepSpeed_Megatron_Tutorial"
scrape_page "https://www.deepspeed.ai/features/" "DeepSpeed_Features"

echo ""
echo "💻 2. GitHub Dökümanları"
echo "======================================"
fetch_github "README.md"
fetch_github "docs/code-docs/source/zero.rst"
fetch_github "docs/code-docs/source/training.rst"

echo ""
echo "📖 3. Advanced Topics"
echo "======================================"
scrape_page "https://www.deepspeed.ai/tutorials/zero-offload/" "DeepSpeed_ZeRO_Offload"
scrape_page "https://www.deepspeed.ai/tutorials/flops-profiler/" "DeepSpeed_FLOPS_Profiler"
scrape_page "https://www.deepspeed.ai/tutorials/automatic-tensor-parallelism/" "DeepSpeed_Tensor_Parallelism"

echo ""
echo "======================================"
echo "✅ DeepSpeed Öğrenme Tamamlandı!"
echo ""
curl -s "$BACKEND_URL/api/health"

