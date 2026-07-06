import ChatBox from './components/ChatBox';
import './App.css';

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>💧 INGRES Groundwater AI</h1>
        <p>Ask about groundwater conditions across Tamil Nadu</p>
      </header>
      <div className="main-content">
        <div className="chat-container">
          <ChatBox />
        </div>
      </div>
    </div>
  );
}

export default App;
