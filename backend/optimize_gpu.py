with open('rag_engine.py', 'r') as f:
    content = f.read()

# Import ekle
if 'import torch' not in content:
    content = 'import torch\n' + content

# GPU device ekle (init sonrasına)
old_init = '''self.initialized = True
            logger.info(f"ChromaDB initialized successfully at {persist_dir}")'''

new_init = '''self.initialized = True
            
            # GPU kullan
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"ChromaDB initialized on {self.device} at {persist_dir}")'''

content = content.replace(old_init, new_init)

with open('rag_engine.py', 'w') as f:
    f.write(content)

print("✅ GPU optimizasyonu eklendi!")
