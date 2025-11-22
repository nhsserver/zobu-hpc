import { useState, useEffect } from 'react';
import axios from 'axios';
import { FileText, Upload, CheckCircle } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const DocumentManagement = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [description, setDescription] = useState('');

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await axios.get(`${API}/documents`);
      setDocuments(response.data);
    } catch (error) {
      console.error('Failed to load documents:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0]);
  };

  const uploadDocument = async () => {
    if (!selectedFile) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('description', description);

    try {
      await axios.post(`${API}/documents/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setSelectedFile(null);
      setDescription('');
      loadDocuments();
      alert('Doküman başarıyla yüklendi ve AI eğitildi!');
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Doküman yüklenirken hata oluştu');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">HPC Doküman Yönetimi</h1>
        <p className="text-gray-300">ZOBU'yu eğitmek için HPC dokümanlarını yükleyin</p>
      </div>

      {/* Upload Section */}
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-8 border border-white/20">
        <h2 className="text-2xl font-semibold mb-4 flex items-center gap-2">
          <Upload className="w-6 h-6 text-purple-400" />
          Yeni Doküman Yükle
        </h2>
        
        <div className="space-y-4">
          <div className="border-2 border-dashed border-white/20 rounded-xl p-8 text-center hover:border-purple-500 transition-colors">
            <input
              type="file"
              accept=".pdf,.txt,.md"
              onChange={handleFileChange}
              className="hidden"
              id="file-upload"
            />
            <label htmlFor="file-upload" className="cursor-pointer">
              <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
              {selectedFile ? (
                <p className="text-lg text-purple-400">{selectedFile.name}</p>
              ) : (
                <div>
                  <p className="text-lg mb-2">Dosya seçin veya sürükleyin</p>
                  <p className="text-sm text-gray-400">PDF, TXT veya Markdown dosyaları desteklenir</p>
                </div>
              )}
            </label>
          </div>

          <textarea
            placeholder="Doküman hakkında kısa açıklama (opsiyonel)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full bg-white/5 border border-white/20 rounded-lg p-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
            rows="3"
          />

          <button
            onClick={uploadDocument}
            disabled={!selectedFile || uploading}
            className="w-full bg-gradient-to-r from-purple-500 to-pink-500 px-6 py-3 rounded-xl hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
          >
            {uploading ? 'Yükleniyor...' : 'Yükle ve AI\'yi Eğit'}
          </button>
        </div>
      </div>

      {/* Recommended Documents */}
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-8 border border-white/20">
        <h2 className="text-2xl font-semibold mb-4">Tavsiye Edilen HPC Dokümanları</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-white/5 rounded-lg p-4">
            <h3 className="font-semibold text-lg mb-2">Resmi Dokümanlar</h3>
            <ul className="space-y-2 text-sm text-gray-300">
              <li>• Slurm Workload Manager Documentation</li>
              <li>• OpenMPI User Guide</li>
              <li>• NVIDIA HPC SDK Documentation</li>
              <li>• NCCL Documentation</li>
            </ul>
          </div>
          <div className="bg-white/5 rounded-lg p-4">
            <h3 className="font-semibold text-lg mb-2">Akademik Kaynaklar</h3>
            <ul className="space-y-2 text-sm text-gray-300">
              <li>• HPC Cluster Design Papers (arXiv)</li>
              <li>• IEEE HPC Optimization Studies</li>
              <li>• Parallel Computing Best Practices</li>
              <li>• Network Topology Research</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Documents List */}
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
        <h2 className="text-2xl font-semibold mb-4">Yüklü Dokümanlar ({documents.length})</h2>
        
        {loading ? (
          <div className="text-center text-gray-400 py-8">Yükleniyor...</div>
        ) : documents.length === 0 ? (
          <div className="text-center text-gray-400 py-8">
            <FileText className="w-16 h-16 mx-auto mb-4 opacity-50" />
            <p>Henüz doküman yüklenmemiş</p>
          </div>
        ) : (
          <div className="space-y-3">
            {documents.map((doc) => (
              <div key={doc.id} className="bg-white/5 rounded-lg p-4 hover:bg-white/10 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex gap-3">
                    <FileText className="w-5 h-5 text-purple-400 mt-1" />
                    <div>
                      <h3 className="font-semibold text-lg">{doc.filename}</h3>
                      <p className="text-sm text-gray-400">
                        {doc.metadata?.description || 'Açıklama yok'}
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        Yüklenme: {new Date(doc.uploaded_at).toLocaleDateString('tr-TR')}
                      </p>
                    </div>
                  </div>
                  <CheckCircle className="w-5 h-5 text-green-400" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default DocumentManagement;