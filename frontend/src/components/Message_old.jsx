function Message({ text, sender, data, trend, recommendations }) {
  const getStatusColor = (category) => {
    const colors = {
      'safe': '#52c41a',
      'semi_critical': '#faad14',
      'critical': '#fa8c16',
      'over_exploited': '#ff4d4f',
      'salinity': '#1890ff'
    };
    return colors[category] || '#666';
  };

  const getStatusEmoji = (category) => {
    const emojis = {
      'safe': '🟢',
      'semi_critical': '🟡',
      'critical': '🟠',
      'over_exploited': '🔴',
      'salinity': '🔵'
    };
    return emojis[category] || '';
  };

  const renderSimpleChart = (recharge, draft) => {
    const maxValue = Math.max(recharge, draft);
    const rechargeWidth = (recharge / maxValue) * 100;
    const draftWidth = (draft / maxValue) * 100;
    
    return (
      <div className="simple-chart">
        <div className="chart-row">
          <span className="chart-label">Recharge:</span>
          <div className="chart-bar-container">
            <div 
              className="chart-bar recharge" 
              style={{ width: `${rechargeWidth}%` }}
            >
              <span className="chart-value">{recharge} MCM</span>
            </div>
          </div>
        </div>
        <div className="chart-row">
          <span className="chart-label">Extraction:</span>
          <div className="chart-bar-container">
            <div 
              className="chart-bar extraction" 
              style={{ width: `${draftWidth}%` }}
            >
              <span className="chart-value">{draft} MCM</span>
            </div>
          </div>
        </div>
      </div>
    );
  };

  if (sender === 'bot' && data) {
    // Parse text sections
    const sections = text.split('\n\n');
    const mainExplanation = sections[0];
    
    return (
      <div className="message bot">
        <div className="status-card">
          <h3>📍 {data.location}</h3>
          <div 
            className="status-badge" 
            style={{ backgroundColor: getStatusColor(data.stage_category) }}
          >
            {getStatusEmoji(data.stage_category)} {data.stage_category.toUpperCase().replace('_', ' ')}
          </div>
          
          <div className="explanation">
            {mainExplanation}
          </div>

          {/* Visual Chart */}
          <div className="chart-section">
            <h4>Water Balance</h4>
            {renderSimpleChart(data.recharge, data.draft)}
          </div>

          {/* Trend Section */}
          {trend && trend.length > 1 && (
            <div className="trend-section">
              <h4>📊 Historical Trend</h4>
              <div className="trend-list">
                {trend.slice(-5).map((item, idx) => (
                  <div key={idx} className="trend-item">
                    <span className="trend-year">{item.year}</span>
                    <span className="trend-status">
                      {getStatusEmoji(item.category)} {item.category.replace('_', ' ')}
                    </span>
                    <span className="trend-value">{item.draft} MCM</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommendations */}
          {recommendations && recommendations.length > 0 && (
            <div className="recommendations-section">
              <h4>💡 Recommended Actions</h4>
              <ul className="recommendations-list">
                {recommendations.map((rec, idx) => (
                  <li key={idx}>{rec}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Technical Data */}
          <div className="data-panel">
            <h4>📈 Technical Data ({data.year})</h4>
            <div className="data-row">
              <span>Recharge:</span>
              <strong>{data.recharge} MCM</strong>
            </div>
            <div className="data-row">
              <span>Extraction:</span>
              <strong>{data.draft} MCM</strong>
            </div>
            <div className="data-row">
              <span>Availability:</span>
              <strong>{data.availability} MCM</strong>
            </div>
            <div className="data-row">
              <span>Extraction Stage:</span>
              <strong>{data.stage_pct}%</strong>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`message ${sender}`}>
      <div className="message-content">
        {text.split('\n').map((line, i) => (
          <p key={i}>{line}</p>
        ))}
      </div>
    </div>
  );
}

export default Message;
