with open('rag_engine.py', 'r') as f:
    content = f.read()

# Settings'e thread limiti ekle
old_settings = '''settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )'''

new_settings = '''settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True,
                    chroma_server_thread_pool_size=2
                )'''

content = content.replace(old_settings, new_settings)

with open('rag_engine.py', 'w') as f:
    f.write(content)

print("✅ ChromaDB optimize edildi!")
