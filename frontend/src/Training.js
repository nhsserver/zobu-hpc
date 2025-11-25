import { useState, useEffect } from 'react';
import axios from 'axios';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { BookOpen, FileText, Database, TrendingUp } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Training = () => {
  const [documents, setDocuments] = useState([]);
  const [stats, setStats] = useState(null);
  const [categories, setCategories] = useState({});

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [docsRes, healthRes] = await Promise.all([
        axios.get(`${API}/documents`),
        axios.get(`${API}/health`)
      ]);
      
      setDocuments(docsRes.data);
      setStats(healthRes.data);
      
      // Kategorilere ayır
      const cats = {};
      docsRes.data.forEach(doc => {
        const desc = doc.metadata?.description || 'Diğer';
        const category = desc.split('-')[0].trim();
        if (!cats[category]) cats[category] = [];
        cats[category].push(doc);
      });
      setCategories(cats);
    } catch (e) {
      console.error('Veri yüklenemedi:', e);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-8">
      <div className="container mx-auto">
        <h1 className="text-4xl font-bold text-white mb-8">
          📚 ZOBU Eğitim Takibi
        </h1>

        {/* İstatistikler */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="p-6">
              <div className="flex items-center gap-4">
                <FileText className="w-8 h-8 text-blue-400" />
                <div>
                  <p className="text-slate-400 text-sm">Toplam Döküman</p>
                  <p className="text-3xl font-bold text-white">{documents.length}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="p-6">
              <div className="flex items-center gap-4">
                <Database className="w-8 h-8 text-green-400" />
                <div>
                  <p className="text-slate-400 text-sm">RAG Chunks</p>
                  <p className="text-3xl font-bold text-white">
                    {stats?.rag_documents?.toLocaleString() || 0}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="p-6">
              <div className="flex items-center gap-4">
                <BookOpen className="w-8 h-8 text-purple-400" />
                <div>
                  <p className="text-slate-400 text-sm">Kategoriler</p>
                  <p className="text-3xl font-bold text-white">
                    {Object.keys(categories).length}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="p-6">
              <div className="flex items-center gap-4">
                <TrendingUp className="w-8 h-8 text-orange-400" />
                <div>
                  <p className="text-slate-400 text-sm">AI Durumu</p>
                  <p className="text-xl font-bold text-green-400">
                    {stats?.ollama_connected ? 'Aktif ✓' : 'Pasif'}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Kategoriler */}
        <div className="space-y-6">
          {Object.entries(categories).map(([category, docs]) => (
            <Card key={category} className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-white flex items-center justify-between">
                  <span>{category}</span>
                  <Badge variant="secondary">{docs.length} döküman</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid gap-2">
                  {docs.map(doc => (
                    <div
                      key={doc.id}
                      className="p-3 bg-slate-700 rounded-lg flex items-center justify-between"
                    >
                      <div>
                        <p className="text-white font-medium">{doc.filename}</p>
                        <p className="text-slate-400 text-sm">
                          {doc.metadata?.description || 'Açıklama yok'}
                        </p>
                      </div>
                      <span className="text-xs text-slate-500">
                        {new Date(doc.uploaded_at).toLocaleDateString('tr-TR')}
                      </span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Training;
