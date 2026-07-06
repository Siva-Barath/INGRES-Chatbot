function Message({ msg }) {
  const renderSimpleChart = (recharge, draft) => {
    const maxValue = Math.max(recharge, draft);
    const rechargeWidth = (recharge / maxValue) * 100;
    const draftWidth = (draft / maxValue) * 100;
    
    return (
      <div className="chart-section">
        <h4>Water Balance</h4>
        <div className="chart-row">
          <span className="chart-label">Recharge:</span>
          <div className="chart-bar-container">
            <div className="chart-bar recharge" style={{ width: `${rechargeWidth}%` }}>
              <span className="chart-value">{recharge} MCM</span>
            </div>
          </div>
        </div>
        <div className="chart-row">
          <span className="chart-label">Extraction:</span>
          <div className="chart-bar-container">
            <div className="chart-bar extraction" style={{ width: `${draftWidth}%` }}>
              <span className="chart-value">{draft} MCM</span>
            </div>
          </div>
        </div>
      </div>
    );
  };

  if (msg.role === 'user') {
    return (
      <div className="message user">
        <div className="bubble">{msg.text}</div>
      </div>
    );
  }

  // Assistant message
  return (
    <div className="message assistant">
      <div className="bubble">
        {/* Simple explanation comes first - always */}
        <div className="simple-explanation">
          {msg.text.split('\n\n')[0]}
        </div>

        {/* Data card if available */}
        {msg.data && (
          <>
            {renderSimpleChart(msg.data.recharge, msg.data.draft)}
            
            <div className="data-card">
              <h4>📊 Technical Data ({msg.data.year})</h4>
              <div className="status-badge" className={`status-badge ${msg.data.stage_category}`}>
                {msg.data.stage_category.replace('_', ' ').toUpperCase()}
              </div>
              <div className="data-row">
                <span>Recharge:</span>
                <strong>{msg.data.recharge} MCM</strong>
              </div>
              <div className="data-row">
                <span>Extraction:</span>
                <strong>{msg.data.draft} MCM</strong>
              </div>
              <div className="data-row">
                <span>Availability:</span>
                <strong>{msg.data.availability} MCM</strong>
              </div>
              <div className="data-row">
                <span>Stage:</span>
                <strong>{msg.data.stage_pct}%</strong>
              </div>
            </div>
          </>
        )}

        {/* Trend if available */}
        {msg.trend && msg.trend.length > 1 && (
          <div className="trend-section">
            <h4>📈 Historical Trend</h4>
            {msg.trend.slice(-5).map((item, idx) => (
              <div key={idx} className="trend-item">
                <span style={{ fontWeight: 600, minWidth: '80px' }}>{item.year}</span>
                <span style={{ flex: 1 }}>{item.category.replace('_', ' ')}</span>
                <span style={{ color: '#38bdf8', fontWeight: 600 }}>{item.draft} MCM</span>
              </div>
            ))}
          </div>
        )}

        {/* Recommendations if available */}
        {msg.recommendations && msg.recommendations.length > 0 && (
          <div className="recommendations">
            <h4>💡 What Can Be Done</h4>
            <ul>
              {msg.recommendations.map((rec, idx) => (
                <li key={idx}>{rec}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

export default Message;
