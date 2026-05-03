import { useState, useEffect } from 'react';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import Chatbot from './components/Chatbot';
import { LogOut, LayoutDashboard, MessageSquare } from 'lucide-react';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');

  useEffect(() => {
    if (token) {
      fetch('http://127.0.0.1:8888/auth/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      .then(res => {
        if (!res.ok) throw new Error('Invalid token');
        return res.json();
      })
      .then(data => setUser(data))
      .catch(() => {
        setToken(null);
        localStorage.removeItem('token');
      });
    }
  }, [token]);

  const handleLogout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
  };

  if (!token) {
    return (
      <div className="app-container" style={{ justifyContent: 'center', alignItems: 'center' }}>
        <Login setToken={setToken} />
      </div>
    );
  }

  return (
    <div className="app-container">
      <header className="header">
        <div>
          <h2>AI HR Assistant</h2>
          <p style={{ color: 'var(--text-muted)' }}>Welcome back, {user?.name} ({user?.role})</p>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button 
            className="btn" 
            style={{ backgroundColor: activeTab === 'dashboard' ? 'var(--primary)' : 'rgba(255,255,255,0.1)' }}
            onClick={() => setActiveTab('dashboard')}
          >
            <LayoutDashboard size={18} /> Dashboard
          </button>
          <button 
            className="btn" 
            style={{ backgroundColor: activeTab === 'chat' ? 'var(--primary)' : 'rgba(255,255,255,0.1)' }}
            onClick={() => setActiveTab('chat')}
          >
            <MessageSquare size={18} /> HR Chatbot
          </button>
          <button className="btn" style={{ backgroundColor: 'var(--danger)' }} onClick={handleLogout}>
            <LogOut size={18} /> Logout
          </button>
        </div>
      </header>

      <main>
        {activeTab === 'dashboard' ? <Dashboard user={user} /> : <Chatbot token={token} />}
      </main>
    </div>
  );
}

export default App;
