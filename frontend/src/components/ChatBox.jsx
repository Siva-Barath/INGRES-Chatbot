import { useState } from 'react';
import Message from './Message';
import InputBar from './InputBar';
import { askChatbot } from '../services/api';

function ChatBox() {
  const [messages, setMessages] = useState([
    { 
      sender: 'bot', 
      text: 'Hello! I\'m your INGRES Groundwater AI Assistant. 💧\n\nI can help you understand groundwater conditions across Tamil Nadu in simple language.\n\nTry asking:\n• "What is the status of Salem?"\n• "Show trend for Coimbatore"\n• "List over-exploited districts"' 
    }
  ]);
  const [loading, setLoading] = useState(false);

  const handleSend = async (text) => {
    const userMessage = { sender: 'user', text };
    setMessages((prev) => [...prev, userMessage]);
    
    setLoading(true);
    
    try {
      const response = await askChatbot(text);
      
      const botMessage = {
        sender: 'bot',
        text: response.answer,
        data: response.data,
        trend: response.trend,
        recommendations: response.recommendations
      };
      
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = {
        sender: 'bot',
        text: 'Sorry, I encountered an error. Please try again.'
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
    
    setLoading(false);
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, i) => (
          <Message 
            key={i} 
            text={msg.text} 
            sender={msg.sender} 
            data={msg.data}
            trend={msg.trend}
            recommendations={msg.recommendations}
          />
        ))}
        {loading && <div style={{ color: '#9ca3af', fontSize: '14px' }}>Analyzing groundwater data...</div>}
      </div>
      <InputBar onSend={handleSend} disabled={loading} />
    </div>
  );
}

export default ChatBox;
