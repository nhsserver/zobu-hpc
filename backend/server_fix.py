# Bu script server.py dosyasını düzeltecektir
import re

with open('server.py', 'r') as f:
    content = f.read()

# 1. ssh_manager importunu geçici olarak yorum satırına alıyoruz
content = content.replace('from ssh_manager import ssh_manager', '# from ssh_manager import ssh_manager  # Geçici kapalı')

# 2. Startup'ta MongoDB'den RAG'e sync ekleniyor
startup_code = '''
# Startup: MongoDB belgelerini RAG ile senkronize et
@app.on_event("startup")
async def startup_sync_documents():
    """MongoDB belgelerini RAG ile başlangıçta senkronize et"""
    try:
        docs_in_db = await db.documents.count_documents({})
        rag_stats = await rag_engine.get_stats()
        rag_count = rag_stats.get("total_chunks", 0)
        
        logger.info(f"Startup: MongoDB={docs_in_db} docs, RAG={rag_count} chunks")
        
        # Eğer RAG boş ve MongoDB'de belge varsa tekrar senkronize et
        if docs_in_db > 0 and rag_count == 0:
            logger.info("RAG boş, MongoDB'den yeniden senkronizasyon yapılıyor...")
            documents = await db.documents.find({}, {"_id": 0}).to_list(1000)
            
            upload_dir = Path(ROOT_DIR) / "uploads"
            for doc in documents:
                doc_id = doc.get("id")
                filename = doc.get("filename")
                file_path = upload_dir / filename
                
                if file_path.exists():
                    try:
                        async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content_text = await f.read()
                        
                        await rag_engine.add_document(
                            doc_id,
                            content_text,
                            {"filename": filename, "description": doc.get("metadata", {}).get("description", "")}
                        )
                        logger.info(f"Yeniden senkronize edildi: {filename}")
                    except Exception as e:
                        logger.warning(f"{filename} için yeniden senkronizasyon başarısız: {e}")
            
            logger.info("Yeniden senkronizasyon tamamlandı!")
    except Exception as e:
        logger.error(f"Startup sync hatası: {e}")

'''

# @app.on_event("shutdown") satırından önce startup kodunu ekle
content = content.replace('@app.on_event("shutdown")', startup_code + '\n@app.on_event("shutdown")')

with open('server.py', 'w') as f:
    f.write(content)

print("✅ server.py düzeltildi!")
