function InsightsPanel({ currentData, trend, recommendations }) {
  const getRiskLevel = (category) => {
    const levels = {
      'safe': { text: 'Low Risk', class: 'safe', emoji: '🟢' },
      'semi_critical': { text: 'Medium Risk', class: 'semi-critical', emoji: '🟡' },
      'critical': { text: 'High Risk', class: 'critical', emoji: '🟠' },
      'over_exploited': { text: 'Critical Risk', class: 'over-exploited', emoji: '🔴' }
    };
    return levels[category] || levels['safe'];
  };

  const getSimpleExplanation = (category) => {
    const explanations = {
      'safe': 'Water use is sustainable. Nature can refill what people use.',
      'semi_critical': 'Water levels need monitoring. Use is approaching limits.',
      'critical': 'Water stress is high. Immediate conservation needed.',
      'over_exploited': 'More water is pumped than nature can refill. Wells may dry up.'
    };
    return explanations[category] || '';
  };

  if (!currentData) {
    return (
      <div className="insights-panel">
        <h3>📊 Insights</h3>
        <div className="empty-insights">
          <div className="empty-insights-icon">💧</div>
          <p>Ask about a location to see detailed insights and recommendations</p>
        </div>
      </div>
    );
  }

  const risk = getRiskLevel(currentData.stage_category);
  const explanation = getSimpleExplanation(currentData.stage_category);

  return (
    <div className="insights-panel">
      <h3>📊 Insights</h3>

      {/* Risk Level Card */}
      <div className="insight-card">
        <h4>🎯 Risk Level</h4>
        <div className={`risk-indicator ${risk.class}`}>
          {risk.emoji} {risk.text}
        </div>
        <p>{explanation}</p>
      </div>

      {/* Water Balance Card */}
      <div className="insight-card">
        <h4>💧 Water Balance</h4>
        <p style={{ marginBottom: '12px' }}>
          <strong>Recharge:</strong> {currentData.recharge} MCM<br/>
          <strong>Extraction:</strong> {currentData.draft} MCM
        </p>
        {currentData.draft > currentData.recharge ? (
          <p style={{ color: '#c62828', fontWeight: 500 }}>
            ⚠️ Extraction is {Math.round((currentData.draft / currentData.recharge - 1) * 100)}% higher than recharge
          </p>
        ) : (
          <p style={{ color: '#2e7d32', fontWeight: 500 }}>
            ✓ Extraction is within safe limits
          </p>
        )}
      </div>

      {/* Trend Card */}
      {trend && trend.length > 1 && (
        <div className="insight-card">
          <h4>📈 Trend</h4>
          <p>
            {trend[0].category === currentData.stage_category 
              ? 'Status has remained stable over recent years'
              : trend[0].category < currentData.stage_category
              ? '⚠️ Groundwater stress has been increasing'
              : '✓ Groundwater situation has been improving'}
          </p>
        </div>
      )}

      {/* Recommendations Card */}
      {recommendations && recommendations.length > 0 && (
        <div className="insight-card">
          <h4>💡 What Can Be Done</h4>
          <ul style={{ margin: '8px 0 0 0', paddingLeft: '20px' }}>
            {recommendations.slice(0, 4).map((rec, idx) => (
              <li key={idx} style={{ marginBottom: '8px', fontSize: '13px', color: '#555', lineHeight: '1.5' }}>
                {rec}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default InsightsPanel;
