with open('App.js', 'r') as f:
    content = f.read()

# Import ekle
if 'import Training from' not in content:
    import_line = 'import { useEffect } from "react";'
    content = content.replace(import_line, 
        import_line + '\nimport Training from "@/Training";')

# Route ekle (</Routes> önüne)
if '<Route path="/training"' not in content:
    routes_end = '</Routes>'
    new_route = '          <Route path="/training" element={<Training />} />\n        ' + routes_end
    content = content.replace(routes_end, new_route)

with open('App.js', 'w') as f:
    f.write(content)

print("✅ App.js güncellendi!")
