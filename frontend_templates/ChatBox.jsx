import { useState } from 'react';
import Message from './Message';
import InputBar from './InputBar';
import { askChatbot } from '../services/api';

function ChatBox() {
  const [messages, setMessages] = useState([
    { sender: 'bot', text: 'Hello! Ask me about groundwater in Tamil Nadu.\n\nTry:\n- "What is the status of Salem?"\n- "Show trend for Coimbatore"\n- "List over-exploited districts"' }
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
        data: response.data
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
    <div className="chatbox">
      <div className="messages">
        {messages.map((msg, i) => (
          <Message key={i} text={msg.text} sender={msg.sender} data={msg.data} />
        ))}
        {loading && <Message sender="bot" text="Thinking..." />}
      </div>
      <InputBar onSend={handleSend} disabled={loading} />
    </div>
  );
}

export default ChatBox;
