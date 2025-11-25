#!/bin/bash

BACKEND_URL="http://localhost:9628"
DOWNLOAD_DIR="$HOME/zobu-full/backend/openchami_deep"
mkdir -p "$DOWNLOAD_DIR"

echo "🚀 OpenCHAMI Derinlemesine Öğrenme Başlıyor..."
echo "================================================"

# Fonksiyon: Daha iyi web scraping
scrape_page() {
    local url="$1"
    local description="$2"
    local filename=$(echo "$description" | tr ' ' '_' | tr -cd '[:alnum:]_').txt
    
    echo "📥 $description"
    echo "   URL: $url"
    
    # wget ile rekursif al (daha iyi)
    wget -q -O "$DOWNLOAD_DIR/$filename" \
        --user-agent="Mozilla/5.0" \
        --timeout=30 \
        "$url"
    
    # HTML'den text çıkar
    if [ -s "$DOWNLOAD_DIR/$filename" ]; then
        # pandoc varsa kullan, yoksa lynx
        if command -v pandoc &> /dev/null; then
            pandoc -f html -t plain "$DOWNLOAD_DIR/$filename" -o "$DOWNLOAD_DIR/${filename}.clean"
            mv "$DOWNLOAD_DIR/${filename}.clean" "$DOWNLOAD_DIR/$filename"
        elif command -v lynx &> /dev/null; then
            lynx -dump "$DOWNLOAD_DIR/$filename" > "$DOWNLOAD_DIR/${filename}.clean"
            mv "$DOWNLOAD_DIR/${filename}.clean" "$DOWNLOAD_DIR/$filename"
        fi
        
        # ZOBU'ya yükle
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/$filename" \
            -F "description=$description" \
            -s -o /dev/null && echo "   ✅ Yüklendi"
    else
        echo "   ❌ İndirilemedi"
    fi
    sleep 1
}

# GitHub repo'ları daha detaylı çek
fetch_github_deep() {
    local repo="$1"
    echo "💻 GitHub: $repo"
    
    # README
    wget -q -O "$DOWNLOAD_DIR/${repo}_README.md" \
        "https://raw.githubusercontent.com/OpenCHAMI/$repo/main/README.md" 2>/dev/null || \
    wget -q -O "$DOWNLOAD_DIR/${repo}_README.md" \
        "https://raw.githubusercontent.com/OpenCHAMI/$repo/master/README.md"
    
    # docs/ klasörü varsa
    wget -q -O "$DOWNLOAD_DIR/${repo}_DOCS.txt" \
        -r -np -nH --cut-dirs=3 -R "index.html*" \
        "https://github.com/OpenCHAMI/$repo/tree/main/docs/" 2>/dev/null
    
    # Yükle
    [ -s "$DOWNLOAD_DIR/${repo}_README.md" ] && \
        curl -X POST "$BACKEND_URL/api/documents/upload" \
            -F "file=@$DOWNLOAD_DIR/${repo}_README.md" \
            -F "description=OpenCHAMI $repo - README" -s -o /dev/null && \
        echo "   ✅ README yüklendi"
}

echo ""
echo "📚 1. OpenCHAMI Resmi Dökümanlar (Detaylı)"
echo "=============================================="
scrape_page "https://openchami.org/docs/" "OpenCHAMI_Main_Documentation"
scrape_page "https://openchami.org/docs/software/" "OpenCHAMI_Software_Overview"
scrape_page "https://openchami.org/docs/software/smd/" "OpenCHAMI_SMD_Documentation"
scrape_page "https://openchami.org/docs/software/bss/" "OpenCHAMI_BSS_Documentation"
scrape_page "https://openchami.org/docs/software/cloud-init/" "OpenCHAMI_CloudInit_Documentation"
scrape_page "https://openchami.org/docs/software/magellan/" "OpenCHAMI_Magellan_Documentation"
scrape_page "https://openchami.org/docs/guides/openchami-quickstart-guide/" "OpenCHAMI_Quickstart_Guide"
scrape_page "https://openchami.org/docs/architecture/" "OpenCHAMI_Architecture"

echo ""
echo "💻 2. GitHub Repositories (Detaylı)"
echo "=============================================="
fetch_github_deep "ochami"
fetch_github_deep "smd"
fetch_github_deep "bss"
fetch_github_deep "magellan"
fetch_github_deep "cloud-init"
fetch_github_deep "deployment-recipes"
fetch_github_deep "roadmap"

echo ""
echo "📖 3. Blog Yazıları"
echo "=============================================="
scrape_page "https://openchami.org/blog/2024/10/re-introducing-openchami/" "OpenCHAMI_Blog_ReIntroducing"
scrape_page "https://openchami.org/blog/2024/09/openchami-whats-in-a-name/" "OpenCHAMI_Blog_WhatsInAName"

echo ""
echo "🏢 4. Proje Bilgileri"
echo "=============================================="
scrape_page "https://hpsf.io/projects/openchami/" "OpenCHAMI_HPSF_Project"

echo ""
echo "================================================"
echo "✅ OpenCHAMI Derinlemesine Öğrenme Tamamlandı!"
echo ""
echo "📊 İstatistikler:"
curl -s "$BACKEND_URL/api/health"
echo ""
echo "📁 İndirilen dosyalar:"
ls -lh "$DOWNLOAD_DIR" | wc -l
echo " dosya indirildi"

