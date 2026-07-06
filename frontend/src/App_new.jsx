import { useState } from 'react';
import Message from './components/Message';
import InputBar from './components/InputBar';
import { askChatbot } from './services/api';
import './App_new.css';

function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Hello! I\'m your INGRES Groundwater AI Assistant. 💧\n\nI can help you understand groundwater conditions across Tamil Nadu in simple language.\n\nTry asking:\n• "What is the status of Salem?"\n• "Show trend for Coimbatore"\n• "List over-exploited districts"'
    }
  ]);
  const [loading, setLoading] = useState(false);

  const handleSend = async (text) => {
    const userMessage = { role: 'user', text };
    setMessages((prev) => [...prev, userMessage]);
    
    setLoading(true);
    
    try {
      const response = await askChatbot(text);
      
      const botMessage = {
        role: 'assistant',
        text: response.answer,
        data: response.data,
        trend: response.trend,
        recommendations: response.recommendations
      };
      
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        text: 'Sorry, I encountered an error. Please try again.'
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
    
    setLoading(false);
  };

  return (
    <div className="app">
      <header className="header">
        💧 INGRES Groundwater AI
      </header>

      <div className="chat-container">
        <div className="chat-window">
          {messages.map((msg, i) => (
            <Message key={i} msg={msg} />
          ))}
          {loading && (
            <div style={{ color: '#9ca3af', fontSize: '14px' }}>
              Analyzing groundwater data...
            </div>
          )}
        </div>

        <InputBar onSend={handleSend} disabled={loading} />
      </div>
    </div>
  );
}

export default App;
