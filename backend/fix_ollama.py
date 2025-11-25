with open('ollama_client.py', 'r') as f:
    content = f.read()

# llama2 -> llama3.1:8b değiştir
content = content.replace('self.model = "llama2"', 'self.model = "llama3.1:8b"')

with open('ollama_client.py', 'w') as f:
    f.write(content)

print("✅ Ollama model adı güncellendi: llama3.1:8b")
