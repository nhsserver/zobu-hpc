import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Server, Plus, RefreshCw, CheckCircle, XCircle, Cpu, HardDrive, Monitor, Network, Search } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ClusterManagement = () => {
  const [clusters, setClusters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [testingConnection, setTestingConnection] = useState({});
  const [discoveringHardware, setDiscoveringHardware] = useState({});
  const [formData, setFormData] = useState({
    name: '',
    management_node_ip: '',
    ssh_username: '',
    ssh_password: '',
    ssh_key_path: '',
    ssh_key_content: '',
    ssh_port: 22,
    description: ''
  });

  useEffect(() => {
    loadClusters();
  }, []);

  const loadClusters = async () => {
    try {
      const response = await axios.get(`${API}/clusters/`);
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
      await axios.post(`${API}/clusters/`, formData);
      setShowAddForm(false);
      setFormData({
        name: '',
        management_node_ip: '',
        ssh_username: '',
        ssh_password: '',
        ssh_key_path: '',
        ssh_key_content: '',
        ssh_port: 22,
        description: ''
      });
      loadClusters();
      alert('✅ Cluster başarıyla eklendi!');
    } catch (error) {
      console.error('Failed to add cluster:', error);
      alert('❌ Cluster eklenirken hata: ' + (error.response?.data?.detail || error.message));
    }
  };

  const testConnection = async (clusterId) => {
    setTestingConnection({ ...testingConnection, [clusterId]: true });
    try {
      const response = await axios.post(`${API}/clusters/${clusterId}/test-connection`);
      if (response.data.success) {
        alert('✅ SSH bağlantısı başarılı!');
      } else {
        alert('❌ SSH bağlantısı başarısız: ' + response.data.message);
      }
    } catch (error) {
      console.error('Connection test failed:', error);
      alert('❌ Bağlantı test edilemedi');
    } finally {
      setTestingConnection({ ...testingConnection, [clusterId]: false });
    }
  };

  const discoverHardware = async (clusterId) => {
    setDiscoveringHardware({ ...discoveringHardware, [clusterId]: true });
    try {
      await axios.post(`${API}/clusters/${clusterId}/discover-hardware`);
      loadClusters();
      alert('✅ Donanım bilgisi güncellendi!');
    } catch (error) {
      console.error('Hardware discovery failed:', error);
      alert('❌ Donanım keşfi başarısız');
    } finally {
      setDiscoveringHardware({ ...discoveringHardware, [clusterId]: false });
    }
  };

  const deleteCluster = async (clusterId) => {
    if (!window.confirm('Bu cluster\'ı silmek istediğinizden emin misiniz?')) return;
    
    try {
      await axios.delete(`${API}/clusters/${clusterId}`);
      loadClusters();
      alert('✅ Cluster silindi');
    } catch (error) {
      console.error('Failed to delete cluster:', error);
      alert('❌ Cluster silinemedi');
    }
  };

  const formatBytes = (gb) => {
    if (!gb) return 'N/A';
    return `${gb} GB`;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      {/* Header */}
      <div className="mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-bold mb-2">🖥️ HPC Cluster Yönetimi</h1>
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
                placeholder="Cluster Adı *"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="text"
                placeholder="Management Node IP *"
                value={formData.management_node_ip}
                onChange={(e) => setFormData({ ...formData, management_node_ip: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="text"
                placeholder="SSH Kullanıcı Adı *"
                value={formData.ssh_username}
                onChange={(e) => setFormData({ ...formData, ssh_username: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
                required
              />
              <input
                type="number"
                placeholder="SSH Port (varsayılan: 22)"
                value={formData.ssh_port}
                onChange={(e) => setFormData({ ...formData, ssh_port: parseInt(e.target.value) })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
              <input
                type="password"
                placeholder="SSH Şifre (opsiyonel)"
                value={formData.ssh_password}
                onChange={(e) => setFormData({ ...formData, ssh_password: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
              <input
                type="text"
                placeholder="SSH Key Dosya Yolu (opsiyonel)"
                value={formData.ssh_key_path}
                onChange={(e) => setFormData({ ...formData, ssh_key_path: e.target.value })}
                className="bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            <textarea
              placeholder="SSH Key İçeriği (opsiyonel)"
              value={formData.ssh_key_content}
              onChange={(e) => setFormData({ ...formData, ssh_key_content: e.target.value })}
              className="w-full bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500 font-mono text-sm"
              rows="3"
            />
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
                Ekle ve Bağlan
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
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {clusters.map((cluster) => (
            <div key={cluster.id} className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20 hover:border-purple-500 transition-colors">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-2xl font-semibold mb-1">{cluster.name}</h3>
                  <p className="text-gray-400 text-sm">{cluster.management_node_ip}</p>
                  <p className="text-gray-500 text-xs mt-1">
                    {cluster.ssh_credentials?.username}@{cluster.management_node_ip}:{cluster.ssh_credentials?.port || 22}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {cluster.status === 'active' ? (
                    <CheckCircle className="w-6 h-6 text-green-400" />
                  ) : (
                    <XCircle className="w-6 h-6 text-red-400" />
                  )}
                </div>
              </div>

              {cluster.description && (
                <p className="text-gray-300 text-sm mb-4 line-clamp-2">{cluster.description}</p>
              )}

              {/* Cluster Stats */}
              <div className="grid grid-cols-2 gap-2 mb-4 text-sm">
                <div className="bg-white/5 rounded-lg p-2">
                  <div className="text-gray-400 text-xs">Total Nodes</div>
                  <div className="text-lg font-semibold">{cluster.total_nodes || 0}</div>
                </div>
                <div className="bg-white/5 rounded-lg p-2">
                  <div className="text-gray-400 text-xs">Online</div>
                  <div className="text-lg font-semibold text-green-400">{cluster.online_nodes || 0}</div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex flex-col gap-2">
                <div className="flex gap-2">
                  <Link
                    to={`/clusters/${cluster.id}`}
                    className="flex-1 bg-gradient-to-r from-purple-500 to-pink-500 px-4 py-2 rounded-lg text-center hover:scale-105 transition-transform text-sm"
                  >
                    Detaylar
                  </Link>
                  <button
                    onClick={() => testConnection(cluster.id)}
                    disabled={testingConnection[cluster.id]}
                    className="bg-blue-500/20 border border-blue-500/50 px-4 py-2 rounded-lg hover:bg-blue-500/30 transition-colors text-sm disabled:opacity-50"
                    title="SSH Test"
                  >
                    {testingConnection[cluster.id] ? '...' : '🔌'}
                  </button>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => discoverHardware(cluster.id)}
                    disabled={discoveringHardware[cluster.id]}
                    className="flex-1 bg-white/10 px-4 py-2 rounded-lg hover:bg-white/20 transition-colors text-sm flex items-center justify-center gap-2 disabled:opacity-50"
                  >
                    {discoveringHardware[cluster.id] ? (
                      <RefreshCw className="w-4 h-4 animate-spin" />
                    ) : (
                      <Search className="w-4 h-4" />
                    )}
                    Hardware Keşfet
                  </button>
                  <button
                    onClick={() => deleteCluster(cluster.id)}
                    className="bg-red-500/20 border border-red-500/50 px-4 py-2 rounded-lg hover:bg-red-500/30 transition-colors text-sm"
                    title="Sil"
                  >
                    🗑️
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ClusterManagement;
