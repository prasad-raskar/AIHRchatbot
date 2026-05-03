import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, FileText } from 'lucide-react';

function Chatbot({ token }) {
  const [messages, setMessages] = useState([
    { id: 1, sender: 'bot', text: "Hi there! I'm your AI HR Assistant. How can I help you today?" }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { id: Date.now(), sender: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8888/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ message: userMessage.text })
      });

      if (!response.ok) throw new Error('API Error');

      const data = await response.json();
      
      const botMessage = { id: Date.now() + 1, sender: 'bot', text: data.reply };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error(error);
      const errorMessage = { id: Date.now() + 1, sender: 'bot', text: "Sorry, I'm having trouble connecting to the server right now." };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const renderMessageText = (text) => {
    const urlRegex = /(http:\/\/[^\s]+\.pdf)/g;
    const parts = text.split(urlRegex);
    
    return parts.map((part, index) => {
      if (part.match(urlRegex)) {
        return (
          <div key={index} style={{ marginTop: '0.75rem', marginBottom: '0.25rem' }}>
            <a 
              href={part} 
              target="_blank" 
              rel="noreferrer" 
              className="btn" 
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: 'var(--primary)', color: 'white', textDecoration: 'none', padding: '0.4rem 0.8rem', fontSize: '0.875rem' }}
            >
              <FileText size={16} /> Download PDF
            </a>
          </div>
        );
      }
      return <span key={index}>{part}</span>;
    });
  };

  return (
    <div className="glass-panel chat-container">
      <div style={{ padding: '1.5rem', borderBottom: '1px solid var(--glass-border)', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: 'var(--primary)', padding: '0.5rem', borderRadius: '50%' }}>
          <Bot size={24} color="white" />
        </div>
        <div>
          <h3 style={{ margin: 0, color: 'white' }}>HR Support Bot</h3>
          <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--success)' }}>Online</p>
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <div key={msg.id} style={{ display: 'flex', gap: '1rem', flexDirection: msg.sender === 'user' ? 'row-reverse' : 'row' }}>
            <div style={{ 
              background: msg.sender === 'user' ? 'rgba(59, 130, 246, 0.2)' : 'rgba(255,255,255,0.1)', 
              padding: '0.5rem', 
              borderRadius: '50%',
              height: 'fit-content'
            }}>
              {msg.sender === 'user' ? <User size={20} /> : <Bot size={20} />}
            </div>
            <div className={`message ${msg.sender}`}>
              {renderMessageText(msg.text)}
            </div>
          </div>
        ))}
        {isLoading && (
          <div style={{ display: 'flex', gap: '1rem', flexDirection: 'row' }}>
             <div style={{ background: 'rgba(255,255,255,0.1)', padding: '0.5rem', borderRadius: '50%', height: 'fit-content' }}>
              <Bot size={20} />
            </div>
            <div className="message bot" style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              <span className="dot-typing">...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSend} className="chat-input-area">
        <input
          type="text"
          className="input-field"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about leave policies, salary, etc..."
          disabled={isLoading}
        />
        <button type="submit" className="btn" disabled={isLoading || !input.trim()}>
          <Send size={18} /> Send
        </button>
      </form>
    </div>
  );
}

export default Chatbot;
