#!/bin/bash

BACKEND_URL="http://localhost:9628"
DOWNLOAD_DIR="$HOME/zobu-full/backend/openchami_docs"
mkdir -p "$DOWNLOAD_DIR"

echo "🚀 OpenCHAMI Öğrenme Başlıyor..."
echo "========================================"

# Fonksiyon: GitHub README'leri çek
fetch_github_repo() {
    local repo_url="$1"
    local repo_name=$(basename "$repo_url")
    
    echo "📥 GitHub Repo: $repo_name"
    
    # README al
    curl -s "https://raw.githubusercontent.com/OpenCHAMI/$repo_name/main/README.md" > "$DOWNLOAD_DIR/${repo_name}_README.md" 2>/dev/null || \
    curl -s "https://raw.githubusercontent.com/OpenCHAMI/$repo_name/master/README.md" > "$DOWNLOAD_DIR/${repo_name}_README.md"
    
    if [ -s "$DOWNLOAD_DIR/${repo_name}_README.md" ]; then
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/${repo_name}_README.md" \
            -F "description=OpenCHAMI - $repo_name GitHub README" -s | jq -r '.filename // "Yüklendi"'
    fi
}

# Fonksiyon: Web sayfası çek
fetch_webpage() {
    local url="$1"
    local description="$2"
    local filename=$(echo "$url" | md5sum | cut -d' ' -f1).txt
    
    echo "📥 Web: $description"
    curl -s "$url" | lynx -dump -stdin > "$DOWNLOAD_DIR/$filename" 2>/dev/null || \
    curl -s "$url" > "$DOWNLOAD_DIR/$filename"
    
    if [ -s "$DOWNLOAD_DIR/$filename" ]; then
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/$filename" \
            -F "description=$description" -s | jq -r '.filename // "Yüklendi"'
    fi
}

echo ""
echo "📚 1. OpenCHAMI Ana Dökümanları"
echo "=================================="
fetch_webpage "https://www.ochami.org/docs/" "OpenCHAMI - Official Documentation"
fetch_webpage "https://www.ochami.org/docs/guides/openchami-quickstart-guide/" "OpenCHAMI - Quickstart Guide"

echo ""
echo "💻 2. GitHub Repositories"
echo "=================================="
# Ana repo'lar
fetch_github_repo "ochami"
fetch_github_repo "smd"
fetch_github_repo "bss"
fetch_github_repo "magellan"
fetch_github_repo "deployment-recipes"
fetch_github_repo "roadmap"

echo ""
echo "📖 3. Blog & Guides"
echo "=================================="
fetch_webpage "https://openchami.org/blog/2024/10/re-introducing-openchami/" "OpenCHAMI - Re-introducing Blog"
fetch_webpage "https://hpsf.io/projects/openchami/" "OpenCHAMI - HPSF Project Page"

echo ""
echo "========================================"
echo "✅ OpenCHAMI Öğrenme Tamamlandı!"
echo ""
echo "📊 İstatistikler:"
curl -s "$BACKEND_URL/api/health" | jq .
echo ""
echo "🌐 ZOBU'ya erişin: http://localhost:3000"

