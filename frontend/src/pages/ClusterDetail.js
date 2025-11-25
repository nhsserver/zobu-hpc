import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { 
  ArrowLeft, RefreshCw, Search, Cpu, HardDrive, 
  Monitor, Network, Server, Activity, Terminal,
  Wifi, Database, Clock
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ClusterDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [cluster, setCluster] = useState(null);
  const [nodes, setNodes] = useState([]);
  const [hardwareInfo, setHardwareInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [discovering, setDiscovering] = useState(false);
  const [discoveringNodes, setDiscoveringNodes] = useState(false);

  useEffect(() => {
    loadClusterData();
  }, [id]);

  const loadClusterData = async () => {
    try {
      const [clusterRes, nodesRes] = await Promise.all([
        axios.get(`${API}/clusters/${id}`),
        axios.get(`${API}/clusters/${id}/nodes`)
      ]);
      
      setCluster(clusterRes.data);
      setNodes(nodesRes.data);
    } catch (error) {
      console.error('Failed to load cluster:', error);
      if (error.response?.status === 404) {
        alert('Cluster bulunamadı');
        navigate('/clusters');
      }
    } finally {
      setLoading(false);
    }
  };

  const discoverHardware = async () => {
    setDiscovering(true);
    try {
      const response = await axios.post(`${API}/clusters/${id}/discover-hardware`);
      setHardwareInfo(response.data);
      alert('✅ Donanım bilgisi güncellendi!');
      loadClusterData();
    } catch (error) {
      console.error('Hardware discovery failed:', error);
      alert('❌ Donanım keşfi başarısız: ' + (error.response?.data?.detail || error.message));
    } finally {
      setDiscovering(false);
    }
  };

  const discoverNodes = async () => {
    const networkRange = prompt('Ağ aralığını girin (örn: 192.168.1.0/24):', '192.168.1.0/24');
    if (!networkRange) return;

    setDiscoveringNodes(true);
    try {
      const response = await axios.post(
        `${API}/clusters/${id}/discover-nodes?network_range=${networkRange}`
      );
      alert(`✅ ${response.data.discovered_nodes} node keşfedildi!`);
      loadClusterData();
    } catch (error) {
      console.error('Node discovery failed:', error);
      alert('❌ Node keşfi başarısız');
    } finally {
      setDiscoveringNodes(false);
    }
  };

  const testConnection = async () => {
    try {
      const response = await axios.post(`${API}/clusters/${id}/test-connection`);
      if (response.data.success) {
        alert('✅ SSH bağlantısı başarılı!');
      } else {
        alert('❌ SSH bağlantısı başarısız: ' + response.data.message);
      }
    } catch (error) {
      alert('❌ Bağlantı test edilemedi');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white flex items-center justify-center">
        <div className="text-xl">Yükleniyor...</div>
      </div>
    );
  }

  if (!cluster) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white flex items-center justify-center">
        <div className="text-xl">Cluster bulunamadı</div>
      </div>
    );
  }

  const hw = hardwareInfo || {};

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      {/* Header */}
      <div className="mb-8">
        <Link to="/clusters" className="inline-flex items-center gap-2 text-gray-300 hover:text-white mb-4">
          <ArrowLeft className="w-5 h-5" />
          Geri
        </Link>
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-4xl font-bold mb-2">{cluster.name}</h1>
            <p className="text-gray-300">{cluster.management_node_ip}</p>
            <p className="text-gray-400 text-sm mt-1">
              {cluster.ssh_credentials?.username}@{cluster.management_node_ip}:{cluster.ssh_credentials?.port || 22}
            </p>
          </div>
          <div className="flex gap-3">
            <button
              onClick={testConnection}
              className="bg-blue-500/20 border border-blue-500/50 px-4 py-2 rounded-lg hover:bg-blue-500/30 transition-colors flex items-center gap-2"
            >
              <Wifi className="w-5 h-5" />
              Bağlantı Test
            </button>
            <button
              onClick={discoverHardware}
              disabled={discovering}
              className="bg-gradient-to-r from-purple-500 to-pink-500 px-4 py-2 rounded-lg hover:scale-105 transition-transform flex items-center gap-2 disabled:opacity-50"
            >
              {discovering ? (
                <RefreshCw className="w-5 h-5 animate-spin" />
              ) : (
                <Search className="w-5 h-5" />
              )}
              Hardware Keşfet
            </button>
            <button
              onClick={discoverNodes}
              disabled={discoveringNodes}
              className="bg-green-500/20 border border-green-500/50 px-4 py-2 rounded-lg hover:bg-green-500/30 transition-colors flex items-center gap-2 disabled:opacity-50"
            >
              {discoveringNodes ? (
                <RefreshCw className="w-5 h-5 animate-spin" />
              ) : (
                <Server className="w-5 h-5" />
              )}
              Node Keşfet
            </button>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-4 border border-white/20">
          <div className="flex items-center gap-3">
            <Server className="w-8 h-8 text-purple-400" />
            <div>
              <div className="text-gray-400 text-sm">Total Nodes</div>
              <div className="text-2xl font-bold">{cluster.total_nodes || 0}</div>
            </div>
          </div>
        </div>
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-4 border border-white/20">
          <div className="flex items-center gap-3">
            <Activity className="w-8 h-8 text-green-400" />
            <div>
              <div className="text-gray-400 text-sm">Online</div>
              <div className="text-2xl font-bold text-green-400">{cluster.online_nodes || 0}</div>
            </div>
          </div>
        </div>
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-4 border border-white/20">
          <div className="flex items-center gap-3">
            <Terminal className="w-8 h-8 text-blue-400" />
            <div>
              <div className="text-gray-400 text-sm">Scheduler</div>
              <div className="text-lg font-bold">{cluster.scheduler_type || 'None'}</div>
            </div>
          </div>
        </div>
        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-4 border border-white/20">
          <div className="flex items-center gap-3">
            <Clock className="w-8 h-8 text-yellow-400" />
            <div>
              <div className="text-gray-400 text-sm">Status</div>
              <div className="text-lg font-bold capitalize">{cluster.status}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Hardware Information */}
      {hw && Object.keys(hw).length > 0 && (
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20 mb-8">
          <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
            <Cpu className="w-6 h-6" />
            Donanım Bilgisi
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* CPU */}
            {hw.cpu_model && (
              <div className="bg-white/5 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <Cpu className="w-5 h-5 text-blue-400" />
                  <h3 className="font-semibold">CPU</h3>
                </div>
                <div className="space-y-1 text-sm">
                  <p><span className="text-gray-400">Model:</span> {hw.cpu_model}</p>
                  <p><span className="text-gray-400">Cores:</span> {hw.cpu_cores}</p>
                  <p><span className="text-gray-400">Threads:</span> {hw.cpu_threads}</p>
                  {hw.cpu_usage !== null && (
                    <p><span className="text-gray-400">Usage:</span> {hw.cpu_usage?.toFixed(1)}%</p>
                  )}
                </div>
              </div>
            )}

            {/* RAM */}
            {hw.ram_total_gb && (
              <div className="bg-white/5 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <Database className="w-5 h-5 text-green-400" />
                  <h3 className="font-semibold">RAM</h3>
                </div>
                <div className="space-y-1 text-sm">
                  <p><span className="text-gray-400">Total:</span> {hw.ram_total_gb} GB</p>
                  <p><span className="text-gray-400">Used:</span> {hw.ram_used_gb} GB</p>
                  <p><span className="text-gray-400">Free:</span> {hw.ram_free_gb} GB</p>
                  {hw.ram_usage_percent && (
                    <div className="mt-2">
                      <div className="w-full bg-white/10 rounded-full h-2">
                        <div 
                          className="bg-gradient-to-r from-green-500 to-blue-500 h-2 rounded-full"
                          style={{ width: `${hw.ram_usage_percent}%` }}
                        />
                      </div>
                      <p className="text-xs text-gray-400 mt-1">{hw.ram_usage_percent?.toFixed(1)}% kullanımda</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* GPU */}
            {hw.gpu_count > 0 && (
              <div className="bg-white/5 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <Monitor className="w-5 h-5 text-purple-400" />
                  <h3 className="font-semibold">GPU ({hw.gpu_count})</h3>
                </div>
                <div className="space-y-2 text-sm">
                  {hw.gpu_models?.map((model, idx) => (
                    <div key={idx} className="bg-white/5 rounded p-2">
                      <p className="font-medium">{model}</p>
                      {hw.gpu_vram_total_gb?.[idx] && (
                        <p className="text-gray-400 text-xs">VRAM: {hw.gpu_vram_total_gb[idx]} GB</p>
                      )}
                      {hw.gpu_usage_percent?.[idx] !== undefined && (
                        <p className="text-gray-400 text-xs">Usage: {hw.gpu_usage_percent[idx]}%</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Disk */}
            {hw.disk_total_gb && (
              <div className="bg-white/5 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <HardDrive className="w-5 h-5 text-orange-400" />
                  <h3 className="font-semibold">Disk</h3>
                </div>
                <div className="space-y-1 text-sm">
                  <p><span className="text-gray-400">Total:</span> {hw.disk_total_gb} GB</p>
                  <p><span className="text-gray-400">Used:</span> {hw.disk_used_gb} GB</p>
                  <p><span className="text-gray-400">Free:</span> {hw.disk_free_gb} GB</p>
                  {hw.disk_usage_percent && (
                    <div className="mt-2">
                      <div className="w-full bg-white/10 rounded-full h-2">
                        <div 
                          className="bg-gradient-to-r from-yellow-500 to-orange-500 h-2 rounded-full"
                          style={{ width: `${hw.disk_usage_percent}%` }}
                        />
                      </div>
                      <p className="text-xs text-gray-400 mt-1">{hw.disk_usage_percent?.toFixed(1)}% kullanımda</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Network */}
            {hw.network_interfaces && hw.network_interfaces.length > 0 && (
              <div className="bg-white/5 rounded-lg p-4 md:col-span-2">
                <div className="flex items-center gap-2 mb-3">
                  <Network className="w-5 h-5 text-cyan-400" />
                  <h3 className="font-semibold">Network Interfaces</h3>
                </div>
                <div className="flex flex-wrap gap-2">
                  {hw.network_interfaces.map((iface, idx) => (
                    <span key={idx} className="bg-white/10 px-3 py-1 rounded-full text-sm">
                      {iface}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Nodes List */}
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
        <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
          <Server className="w-6 h-6" />
          Nodes ({nodes.length})
        </h2>
        {nodes.length === 0 ? (
          <div className="text-center text-gray-400 py-8">
            <p>Henüz node keşfedilmedi</p>
            <button
              onClick={discoverNodes}
              className="mt-4 bg-gradient-to-r from-green-500 to-emerald-500 px-6 py-2 rounded-lg hover:scale-105 transition-transform"
            >
              Node Keşfet
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {nodes.map((node) => (
              <div key={node.id} className="bg-white/5 rounded-lg p-4 border border-white/10 hover:border-purple-500 transition-colors">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-semibold">{node.hostname}</h3>
                    <p className="text-sm text-gray-400">{node.ip_address}</p>
                  </div>
                  <span className={`px-2 py-1 rounded text-xs ${
                    node.status === 'online' ? 'bg-green-500/20 text-green-400' : 
                    node.status === 'offline' ? 'bg-red-500/20 text-red-400' : 
                    'bg-gray-500/20 text-gray-400'
                  }`}>
                    {node.status}
                  </span>
                </div>
                {node.last_seen && (
                  <p className="text-xs text-gray-500">
                    Last seen: {new Date(node.last_seen).toLocaleString()}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ClusterDetail;
