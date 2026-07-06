import ChatBox from './components/ChatBox';
import './App.css';

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>💧 INGRES Groundwater Assistant</h1>
        <p>Ask about groundwater status across Tamil Nadu</p>
      </header>
      <ChatBox />
    </div>
  );
}

export default App;
