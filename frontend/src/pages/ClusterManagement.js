import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Server, Plus, RefreshCw, CheckCircle, XCircle } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ClusterManagement = () => {
  const [clusters, setClusters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    host: '',
    username: '',
    password: '',
    description: ''
  });

  useEffect(() => {
    loadClusters();
  }, []);

  const loadClusters = async () => {
    try {
      const response = await axios.get(`${API}/clusters`);
      setClusters(response.data);
    } catch (error) {
      console.error('Failed to load clusters:', error);
    } finally {
      setLoading(false);
    }
  };

  const addCluster = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/clusters`, formData);
      setShowAddForm(false);
      setFormData({ name: '', host: '', username: '', password: '', description: '' });
      loadClusters();
    } catch (error) {
      console.error('Failed to add cluster:', error);
      alert('Cluster eklenirken hata oluştu');
    }
  };

  const refreshHardware = async (clusterId) => {
    try {
      await axios.post(`${API}/clusters/${clusterId}/discover`);
      loadClusters();
    } catch (error) {
      console.error('Failed to refresh hardware:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      {/* Header */}
      <div className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-bold mb-2">HPC Cluster Yönetimi</h1>
          <p className="text-gray-300">Cluster'larınızı yönetin ve izleyin</p>
        </div>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="bg-gradient-to-r from-purple-500 to-pink-500 px-6 py-3 rounded-xl flex items-center gap-2 hover:scale-105 transition-transform"
        >
          <Plus className="w-5 h-5" />
          Yeni Cluster
        </button>
      </div>

      {/* Add Form */}
      {showAddForm && (
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-8 border border-white/20">
          <h2 className="text-2xl font-semibold mb-4">Yeni Cluster Ekle</h2>
          <form onSubmit={addCluster} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <input
                type="text"
                placeholder="Cluster Adı"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="text"
                placeholder="Host (IP veya Domain)"
                value={formData.host}
                onChange={(e) => setFormData({ ...formData, host: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="text"
                placeholder="Kullanıcı Adı"
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="password"
                placeholder="Şifre"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            <textarea
              placeholder="Açıklama (opsiyonel)"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="w-full bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              rows="2"
            />
            <div className="flex gap-3">
              <button
                type="submit"
                className="bg-gradient-to-r from-green-500 to-emerald-500 px-6 py-2 rounded-lg hover:scale-105 transition-transform"
              >
                Ekle
              </button>
              <button
                type="button"
                onClick={() => setShowAddForm(false)}
                className="bg-white/10 px-6 py-2 rounded-lg hover:bg-white/20 transition-colors"
              >
                İptal
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Clusters List */}
      {loading ? (
        <div className="text-center text-gray-400 text-xl py-12">Yükleniyor...</div>
      ) : clusters.length === 0 ? (
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-12 border border-white/20 text-center">
          <Server className="w-16 h-16 mx-auto mb-4 text-gray-400" />
          <h3 className="text-2xl font-semibold mb-2">Henüz Cluster Yok</h3>
          <p className="text-gray-400 mb-4">Yeni bir cluster ekleyerek başlayın</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {clusters.map((cluster) => (
            <div key={cluster.id} className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20 hover:border-purple-500 transition-colors">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-2xl font-semibold mb-1">{cluster.name}</h3>
                  <p className="text-gray-400 text-sm">{cluster.host}</p>
                </div>
                <div className="flex items-center gap-2">
                  {cluster.status === 'connected' ? (
                    <CheckCircle className="w-6 h-6 text-green-400" />
                  ) : (
                    <XCircle className="w-6 h-6 text-red-400" />
                  )}
                  <span className={cluster.status === 'connected' ? 'text-green-400' : 'text-red-400'}>
                    {cluster.status === 'connected' ? 'Bağlı' : 'Bağlı Değil'}
                  </span>
                </div>
              </div>

              {cluster.description && (
                <p className="text-gray-300 text-sm mb-4">{cluster.description}</p>
              )}

              {cluster.hardware_info && (
                <div className="bg-white/5 rounded-lg p-4 mb-4 space-y-2">
                  <h4 className="font-semibold text-sm text-gray-400 mb-2">Donanım Bilgisi</h4>
                  {cluster.hardware_info.gpu && cluster.hardware_info.gpu !== 'No GPU\n' && (
                    <p className="text-sm"><span className="text-purple-400">GPU:</span> {cluster.hardware_info.gpu.trim()}</p>
                  )}
                  {cluster.hardware_info.memory && (
                    <p className="text-sm"><span className="text-blue-400">RAM:</span> {cluster.hardware_info.memory.split('\n')[0]}</p>
                  )}
                </div>
              )}

              <div className="flex gap-3">
                <Link
                  to={`/clusters/${cluster.id}`}
                  className="flex-1 bg-gradient-to-r from-purple-500 to-pink-500 px-4 py-2 rounded-lg text-center hover:scale-105 transition-transform"
                >
                  Detaylar
                </Link>
                <button
                  onClick={() => refreshHardware(cluster.id)}
                  className="bg-white/10 px-4 py-2 rounded-lg hover:bg-white/20 transition-colors"
                  title="Donanımı Yenile"
                >
                  <RefreshCw className="w-5 h-5" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ClusterManagement;