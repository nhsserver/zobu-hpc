import Training from "./Training";
import '@/App.css';
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import { Home, Server, MessageSquare, FileText, Activity } from 'lucide-react';

import Dashboard from './pages/Dashboard';
import ChatInterface from './pages/ChatInterface';
import ClusterManagement from './pages/ClusterManagement';
import ClusterDetail from './pages/ClusterDetail';
import DocumentManagement from './pages/DocumentManagement';

const Navigation = () => {
  return (
    <nav className="fixed top-0 left-0 right-0 bg-black/50 backdrop-blur-lg border-b border-white/10 z-50">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link to="/" className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400">
          ZOBU
        </Link>
        <div className="flex gap-6">
          <Link to="/" className="text-white hover:text-purple-400 transition-colors flex items-center gap-2">
            <Home className="w-5 h-5" />
            Ana Sayfa
          </Link>
          <Link to="/chat" className="text-white hover:text-purple-400 transition-colors flex items-center gap-2">
            <MessageSquare className="w-5 h-5" />
            AI Chat
          </Link>
          <Link to="/clusters" className="text-white hover:text-purple-400 transition-colors flex items-center gap-2">
            <Server className="w-5 h-5" />
            Cluster'lar
          </Link>
          <Link to="/documents" className="text-white hover:text-purple-400 transition-colors flex items-center gap-2">
            <FileText className="w-5 h-5" />
            Dokümanlar
          </Link>
        </div>
      </div>
    </nav>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Navigation />
        <div className="pt-20">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chat" element={<ChatInterface />} />
            <Route path="/clusters" element={<ClusterManagement />} />
            <Route path="/clusters/:id" element={<ClusterDetail />} />
            <Route path="/documents" element={<DocumentManagement />} />
                    <Route path="/training" element={<Training />} />
        </Routes>
        </div>
      </BrowserRouter>
    </div>
  );
}

export default App;
