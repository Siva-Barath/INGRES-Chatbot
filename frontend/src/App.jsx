import { useState, useEffect } from 'react';
import Message from './components/Message';
import InputBar from './components/InputBar';
import { askChatbot } from './services/api';
import './App.css';

function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      answer: 'Hello! I am the INGRES Groundwater Assistant.\n\nI can help you understand groundwater conditions across Tamil Nadu in simple language.\n\nYou can ask me:\n• Is groundwater safe in Salem?\n• Show groundwater trend for Coimbatore\n• List over-exploited districts\n• List safe districts\n• Compare Salem and Coimbatore',
      suggestions: [
        'Is groundwater safe in Salem?',
        'List over-exploited districts',
        'List safe districts',
        'Compare Salem and Coimbatore'
      ]
    }
  ]);
  const [loading, setLoading] = useState(false);
  const [showGlossary, setShowGlossary] = useState(false);

  const handleSuggestionClick = (suggestion) => {
    handleSend(suggestion);
  };

  const handleSend = async (text) => {
    const userMessage = { role: 'user', text };
    setMessages((prev) => [...prev, userMessage]);
    
    setLoading(true);
    
    try {
      const response = await askChatbot(text);
      
      console.log('=== API RESPONSE ===', response);
      console.log('Has taluk_data:', 'taluk_data' in response);
      
      // Ensure response has proper structure
      const botMessage = {
        role: 'assistant',
        answer: response.answer || response.text || 'No response received',
        text: response.answer || response.text || 'No response received',
        data: response.data || null,
        formatted: response.formatted || null,
        trend: Array.isArray(response.trend) ? response.trend : [],
        trend_summary: response.trend_summary || null,
        recommendations: response.recommendations || null,
        taluk_data: response.taluk_data || null,
        prediction: response.prediction || null,
        debug: response.debug || null,
        suggestions_list: response.suggestions_list || null,
        type: response.type || 'text'
      };
      
      console.log('=== BOT MESSAGE ===', botMessage);
      console.log('Bot message has taluk_data:', 'taluk_data' in botMessage);
      
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        role: 'assistant',
        answer: 'Sorry, I encountered an error. Please try again.',
        text: 'Sorry, I encountered an error. Please try again.',
        type: 'error'
      };
      setMessages((prev) => [...prev, errorMessage]);
    }
    
    setLoading(false);
  };

  return (
    <div style={{ 
      width: '100vw',
      height: '100vh',
      display: 'flex',
      flexDirection: 'column',
      background: '#0f172a',
      margin: 0,
      padding: 0
    }}>
      <div style={{ 
        padding: '20px', 
        background: '#1e293b', 
        borderBottom: '1px solid #334155',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <h1 style={{ margin: 0, fontSize: '24px', color: '#38bdf8', fontWeight: 600 }}>
          💧 INGRES Groundwater AI
        </h1>
        <button
          onClick={() => setShowGlossary(true)}
          title="Explain groundwater terms"
          style={{
            background: 'transparent',
            border: '2px solid #38bdf8',
            borderRadius: '50%',
            width: '32px',
            height: '32px',
            color: '#38bdf8',
            fontSize: '18px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          ?
        </button>
      </div>

      <div style={{ 
        flex: 1, 
        overflowY: 'auto', 
        padding: '30px',
        paddingBottom: '140px'
      }}>
        <div style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '20px',
          maxWidth: '1400px',
          width: '100%',
          margin: '0 auto'
        }}>
          {messages.map((msg, i) => (
            <Message key={i} msg={msg} onSuggestionClick={handleSuggestionClick} />
          ))}
          {loading && (
            <div style={{ color: '#9ca3af', fontSize: '14px', textAlign: 'center' }}>
              Analyzing groundwater data...
            </div>
          )}
        </div>
      </div>

      <div style={{ 
        position: 'fixed',
        bottom: 0,
        left: 0,
        right: 0,
        padding: '20px', 
        borderTop: '1px solid #334155',
        background: '#0f172a',
        display: 'flex',
        justifyContent: 'center'
      }}>
        <div style={{ maxWidth: '1400px', width: '100%' }}>
          <InputBar onSend={handleSend} disabled={loading} />
        </div>
      </div>

      {showGlossary && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.7)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }} onClick={() => setShowGlossary(false)}>
          <div style={{
            background: '#1e293b',
            borderRadius: '12px',
            padding: '30px',
            maxWidth: '600px',
            maxHeight: '80vh',
            overflowY: 'auto',
            border: '1px solid #334155'
          }} onClick={(e) => e.stopPropagation()}>
            <h2 style={{ color: '#38bdf8', marginTop: 0 }}>Groundwater Terms Guide</h2>
            
            <div style={{ color: '#e5e7eb', lineHeight: '1.8' }}>
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Recharge</h3>
              <p>Water that naturally refills underground water sources through rainfall and soil absorption.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Extraction</h3>
              <p>Groundwater pumped out using wells, borewells, or irrigation systems.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Usage</h3>
              <p>The percentage of groundwater being used compared to the safe limit.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Over-Exploited</h3>
              <p>Groundwater extraction exceeds natural recharge and may cause water shortage.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Semi-Critical</h3>
              <p>Groundwater usage is approaching the safe limit and needs monitoring.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Critical</h3>
              <p>Groundwater usage is at the safe limit and requires immediate conservation measures.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>Safe</h3>
              <p>Groundwater use is within sustainable limits.</p>
              
              <h3 style={{ color: '#38bdf8', fontSize: '16px', marginTop: '20px' }}>MCM</h3>
              <p>Million Cubic Meters - a unit to measure large volumes of water.</p>
            </div>
            
            <button
              onClick={() => setShowGlossary(false)}
              style={{
                marginTop: '20px',
                padding: '10px 20px',
                background: '#38bdf8',
                color: '#0f172a',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontWeight: 'bold',
                width: '100%'
              }}
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
