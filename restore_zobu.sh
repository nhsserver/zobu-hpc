#!/bin/bash
BACKUP_DIR=~/zobu_backups

echo "📥 ZOBU Verileri Geri Yükleniyor..."

# En son MongoDB backup'ı bul
LATEST_MONGODB=$(find $BACKUP_DIR -maxdepth 1 -type d -name "mongodb_*" 2>/dev/null | sort -r | head -1)

if [ -z "$LATEST_MONGODB" ]; then
    echo "❌ MongoDB yedek bulunamadı!"
    echo "🔄 Dokümanları yeniden yükleyeyim mi? (y/n)"
    read answer
    if [ "$answer" = "y" ]; then
        cd ~/zobu-full/backend/
        source venv/bin/activate
        
        echo "📚 Dokümanlar yükleniyor... (arka planda)"
        nohup python3 slurm_doc_uploader.py > /tmp/slurm_restore.log 2>&1 &
        nohup python3 hpc_training_uploader.py > /tmp/hpc_restore.log 2>&1 &
        nohup python3 hpc_advanced_training.py > /tmp/hpc_adv_restore.log 2>&1 &
        nohup python3 zobu_final_training.py > /tmp/final_restore.log 2>&1 &
        
        echo "⏳ Yükleme arka planda devam ediyor..."
        echo "📊 İzlemek için: watch -n 5 'curl -s http://localhost:9628/api/health | jq'"
    fi
else
    # MongoDB restore
    echo "📦 MongoDB geri yükleniyor: $(basename $LATEST_MONGODB)"
    mongorestore --drop --db test_database $LATEST_MONGODB/test_database
    echo "✅ Veriler geri yüklendi!"
fi
