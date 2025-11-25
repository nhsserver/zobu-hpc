with open('server.py', 'r') as f:
    content = f.read()

# Startup sync kodunu yoruma al
content = content.replace('@app.on_event("startup")', '# @app.on_event("startup")  # Kapalı')
content = content.replace('async def startup_sync_documents():', '# async def startup_sync_documents():')

# Fonksiyonun içindeki tüm satırları yoruma al
lines = content.split('\n')
new_lines = []
in_startup = False
indent_count = 0

for line in lines:
    if '# @app.on_event("startup")  # Kapalı' in line:
        in_startup = True
        new_lines.append(line)
    elif in_startup and 'async def startup_sync_documents():' in line:
        new_lines.append('# ' + line if not line.strip().startswith('#') else line)
    elif in_startup and '@app.on_event("shutdown")' in line:
        in_startup = False
        new_lines.append(line)
    elif in_startup and line.strip():
        new_lines.append('    # ' + line if not line.strip().startswith('#') else line)
    else:
        new_lines.append(line)

with open('server.py', 'w') as f:
    f.write('\n'.join(new_lines))

print("✅ Startup sync kapatıldı!")
