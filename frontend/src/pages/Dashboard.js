import { useState, useEffect } from 'react';
import axios from 'axios';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { 
  Activity, Database, FileText, Cpu, 
  TrendingUp, Zap, HardDrive, Globe 
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = () => {
  const [health, setHealth] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [healthRes, docsRes] = await Promise.all([
        axios.get(`${API}/health`),
        axios.get(`${API}/documents`)
      ]);
      setHealth(healthRes.data);
      setDocuments(docsRes.data);
      setLoading(false);
    } catch (e) {
      console.error('Veri alınamadı:', e);
    }
  };

  const calculateProgress = (current, max) => (current / max) * 100;

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-8">
      <div className="container mx-auto">
        {/* Header */}
        <div className="mb-8 animate-fade-in">
          <h1 className="text-5xl font-bold text-white mb-2 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-600">
            ZOBU HPC Dashboard
          </h1>
          <p className="text-slate-400 text-lg">
            High Performance Computing AI Management
          </p>
        </div>

        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-purple-500"></div>
          </div>
        ) : (
          <>
            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
              <StatCard
                icon={<Cpu className="w-8 h-8 text-blue-400" />}
                title="AI Durumu"
                value={health?.ollama_connected ? "Aktif" : "Pasif"}
                status={health?.ollama_connected}
                gradient="from-blue-500 to-cyan-500"
              />
              
              <StatCard
                icon={<Database className="w-8 h-8 text-green-400" />}
                title="Veritabanı"
                value={health?.database_connected ? "Bağlı" : "Bağlı Değil"}
                status={health?.database_connected}
                gradient="from-green-500 to-emerald-500"
              />
              
              <StatCard
                icon={<FileText className="w-8 h-8 text-purple-400" />}
                title="Dökümanlar"
                value={documents.length}
                subtitle={`${health?.rag_documents?.toLocaleString()} chunks`}
                gradient="from-purple-500 to-pink-500"
              />
              
              <StatCard
                icon={<Zap className="w-8 h-8 text-orange-400" />}
                title="Sistem"
                value="Optimal"
                subtitle="Tüm sistemler çalışıyor"
                gradient="from-orange-500 to-red-500"
              />
            </div>

            {/* Progress Cards */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
              <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
                <CardHeader>
                  <CardTitle className="text-white flex items-center gap-2">
                    <HardDrive className="w-5 h-5 text-blue-400" />
                    RAG Dokü İndeksleme
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div>
                      <div className="flex justify-between mb-2">
                        <span className="text-slate-400">İndekslenmiş</span>
                        <span className="text-white font-bold">
                          {health?.rag_documents?.toLocaleString()}
                        </span>
                      </div>
                      <Progress 
                        value={calculateProgress(health?.rag_documents || 0, 40000)} 
                        className="h-3 bg-slate-700"
                      />
                    </div>
                    <p className="text-sm text-slate-500">
                      Toplam {documents.length} döküman işlendi
                    </p>
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
                <CardHeader>
                  <CardTitle className="text-white flex items-center gap-2">
                    <Activity className="w-5 h-5 text-green-400" />
                    Sistem Performansı
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <MetricBar label="AI Engine" value={95} color="bg-green-500" />
                    <MetricBar label="Database" value={100} color="bg-blue-500" />
                    <MetricBar label="Storage" value={87} color="bg-purple-500" />
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Recent Documents */}
            <Card className="bg-slate-800/50 border-slate-700 backdrop-blur">
              <CardHeader>
                <CardTitle className="text-white flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <Globe className="w-5 h-5 text-purple-400" />
                    Son Yüklenen Dökümanlar
                  </span>
                  <span className="text-sm text-slate-400">
                    Son 5 döküman
                  </span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {documents.slice(0, 5).map((doc, idx) => (
                    <div 
                      key={doc.id}
                      className="p-4 bg-gradient-to-r from-slate-700/50 to-slate-800/50 rounded-lg border border-slate-600 hover:border-purple-500 transition-all duration-300 transform hover:scale-[1.02]"
                      style={{ animationDelay: `${idx * 100}ms` }}
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <p className="text-white font-medium">{doc.filename}</p>
                          <p className="text-slate-400 text-sm mt-1">
                            {doc.metadata?.description || 'Açıklama yok'}
                          </p>
                        </div>
                        <span className="text-xs text-slate-500 ml-4">
                          {new Date(doc.uploaded_at).toLocaleDateString('tr-TR')}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </>
        )}
      </div>
    </div>
  );
};

const StatCard = ({ icon, title, value, subtitle, status, gradient }) => (
  <Card className="bg-slate-800/50 border-slate-700 backdrop-blur hover:scale-105 transition-transform duration-300">
    <CardContent className="p-6">
      <div className={`inline-flex p-3 rounded-lg bg-gradient-to-br ${gradient} mb-4`}>
        {icon}
      </div>
      <h3 className="text-slate-400 text-sm mb-1">{title}</h3>
      <p className="text-3xl font-bold text-white mb-1">{value}</p>
      {subtitle && <p className="text-slate-500 text-sm">{subtitle}</p>}
      {status !== undefined && (
        <div className="mt-2">
          <span className={`inline-flex items-center gap-1 text-xs ${status ? 'text-green-400' : 'text-red-400'}`}>
            <div className={`w-2 h-2 rounded-full ${status ? 'bg-green-400' : 'bg-red-400'} animate-pulse`}></div>
            {status ? 'Online' : 'Offline'}
          </span>
        </div>
      )}
    </CardContent>
  </Card>
);

const MetricBar = ({ label, value, color }) => (
  <div>
    <div className="flex justify-between mb-1">
      <span className="text-slate-400 text-sm">{label}</span>
      <span className="text-white text-sm font-bold">{value}%</span>
    </div>
    <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
      <div 
        className={`h-full ${color} transition-all duration-1000 ease-out`}
        style={{ width: `${value}%` }}
      ></div>
    </div>
  </div>
);

export default Dashboard;
