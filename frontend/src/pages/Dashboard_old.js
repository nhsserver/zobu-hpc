import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Activity, Server, FileText, MessageSquare } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = () => {
  const [health, setHealth] = useState(null);
  const [clusters, setClusters] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [healthRes, clustersRes, docsRes] = await Promise.all([
        axios.get(`${API}/health`),
        axios.get(`${API}/clusters`),
        axios.get(`${API}/documents`)
      ]);
      
      setHealth(healthRes.data);
      setClusters(clustersRes.data);
      setDocuments(docsRes.data);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <div className="text-white text-xl">Yükleniyor...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-5xl font-bold mb-2 bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400">
          ZOBU
        </h1>
        <p className="text-gray-300 text-lg">HPC Cluster AI Yönetim Sistemi</p>
      </div>

      {/* System Status */}
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-8 border border-white/20">
        <h2 className="text-2xl font-semibold mb-4 flex items-center gap-2">
          <Activity className="w-6 h-6 text-green-400" />
          Sistem Durumu
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-white/5 rounded-lg p-4">
            <p className="text-gray-400 text-sm">Ollama AI</p>
            <p className={`text-2xl font-bold ${health?.ollama_connected ? 'text-green-400' : 'text-red-400'}`}>
              {health?.ollama_connected ? 'Bağlı' : 'Bağlı Değil'}
            </p>
          </div>
          <div className="bg-white/5 rounded-lg p-4">
            <p className="text-gray-400 text-sm">RAG Dokümanları</p>
            <p className="text-2xl font-bold text-blue-400">{health?.rag_documents || 0}</p>
          </div>
          <div className="bg-white/5 rounded-lg p-4">
            <p className="text-gray-400 text-sm">Veritabanı</p>
            <p className={`text-2xl font-bold ${health?.database_connected ? 'text-green-400' : 'text-red-400'}`}>
              {health?.database_connected ? 'Bağlı' : 'Bağlı Değil'}
            </p>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Link to="/chat" className="bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl p-6 hover:scale-105 transition-transform">
          <MessageSquare className="w-12 h-12 mb-4" />
          <h3 className="text-xl font-semibold mb-2">AI Chat</h3>
          <p className="text-white/80 text-sm">Zobu ile sohbet edin</p>
        </Link>
        
        <Link to="/clusters" className="bg-gradient-to-br from-blue-500 to-cyan-500 rounded-2xl p-6 hover:scale-105 transition-transform">
          <Server className="w-12 h-12 mb-4" />
          <h3 className="text-xl font-semibold mb-2">Cluster'lar</h3>
          <p className="text-white/80 text-sm">{clusters.length} cluster kayıtlı</p>
        </Link>
        
        <Link to="/documents" className="bg-gradient-to-br from-green-500 to-emerald-500 rounded-2xl p-6 hover:scale-105 transition-transform">
          <FileText className="w-12 h-12 mb-4" />
          <h3 className="text-xl font-semibold mb-2">Dokümanlar</h3>
          <p className="text-white/80 text-sm">{documents.length} doküman yüklü</p>
        </Link>
        
        <Link to="/training" className="bg-gradient-to-br from-orange-500 to-red-500 rounded-2xl p-6 hover:scale-105 transition-transform">
          <Activity className="w-12 h-12 mb-4" />
          <h3 className="text-xl font-semibold mb-2">Eğitim</h3>
          <p className="text-white/80 text-sm">AI eğitim takibi</p>
        </Link>
      </div>

      {/* Recent Clusters */}
      {clusters.length > 0 && (
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
          <h2 className="text-2xl font-semibold mb-4">Son Cluster'lar</h2>
          <div className="space-y-3">
            {clusters.slice(0, 5).map((cluster) => (
              <Link
                key={cluster.id}
                to={`/clusters/${cluster.id}`}
                className="block bg-white/5 rounded-lg p-4 hover:bg-white/10 transition-colors"
              >
                <div className="flex justify-between items-center">
                  <div>
                    <h3 className="font-semibold text-lg">{cluster.name}</h3>
                    <p className="text-gray-400 text-sm">{cluster.host}</p>
                  </div>
                  <div className={`px-3 py-1 rounded-full text-sm ${
                    cluster.status === 'connected' 
                      ? 'bg-green-500/20 text-green-400' 
                      : 'bg-red-500/20 text-red-400'
                  }`}>
                    {cluster.status === 'connected' ? 'Bağlı' : 'Bağlı Değil'}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;