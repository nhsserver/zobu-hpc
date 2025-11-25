#!/bin/bash
BACKUP_DIR=~/zobu_backups
DATE=$(date +%Y%m%d_%H%M%S)

echo "💾 ZOBU Verileri Yedekleniyor..."

# Backup dizini oluştur
mkdir -p $BACKUP_DIR

# MongoDB dump
echo "📦 MongoDB yedekleniyor..."
mongodump --db test_database --out $BACKUP_DIR/mongodb_$DATE

# Dokümanlar
echo "📚 Dokümanlar yedekleniyor..."
cd ~/zobu-full/backend/
tar -czf $BACKUP_DIR/documents_$DATE.tar.gz \
    slurm_docs/ \
    hpc_training_docs/ \
    hpc_advanced_docs/ \
    zobu_final_training/ \
    2>/dev/null

echo "✅ Yedekleme tamamlandı: $BACKUP_DIR"
ls -lh $BACKUP_DIR/ | tail -5
