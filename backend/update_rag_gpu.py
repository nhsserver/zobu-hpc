import re

with open('rag_engine.py', 'r') as f:
    content = f.read()

# sentence_transformers import ekle
if 'from sentence_transformers import SentenceTransformer' not in content:
    content = content.replace('import torch', 
        'import torch\nfrom sentence_transformers import SentenceTransformer')

# Custom embedding class ekle (class RAGEngine'den önce)
embedding_class = '''
class GPUEmbeddingFunction:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer('all-MiniLM-L6-v2', device=self.device)
        logger.info(f"Embedding model loaded on {self.device}")
    
    def __call__(self, input):
        embeddings = self.model.encode(input, convert_to_tensor=True, device=self.device)
        return embeddings.cpu().tolist()

'''

# Class RAGEngine'den önce ekle
content = content.replace('class RAGEngine:', embedding_class + 'class RAGEngine:')

# Collection oluştururken embedding function kullan
old_create = '''self.collection = self.client.create_collection(
                    name="zobu_docs",
                    metadata={"description": "ZOBU HPC documentation"}
                )'''

new_create = '''self.collection = self.client.create_collection(
                    name="zobu_docs",
                    metadata={"description": "ZOBU HPC documentation"},
                    embedding_function=GPUEmbeddingFunction()
                )'''

content = content.replace(old_create, new_create)

with open('rag_engine.py', 'w') as f:
    f.write(content)

print("✅ NVIDIA GPU embedding eklendi!")
