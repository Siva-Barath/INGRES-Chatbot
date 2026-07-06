import { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function Message({ msg, onSuggestionClick }) {
  const [selectedYear, setSelectedYear] = useState(msg?.data?.year || '2024-2025');
  const [showTechnical, setShowTechnical] = useState(false);
  const [showAllTaluks, setShowAllTaluks] = useState(false);
  const [showAllDistricts, setShowAllDistricts] = useState(false);

  const getStatusColor = (category) => {
    const colors = {
      'safe': '#10b981',
      'semi_critical': '#f59e0b',
      'critical': '#f97316',
      'over_exploited': '#ef4444'
    };
    return colors[category] || '#6b7280';
  };

  const getStatusIcon = (category) => {
    const color = getStatusColor(category);
    return (
      <svg width="12" height="12" viewBox="0 0 12 12" style={{ display: 'inline-block', marginRight: '6px' }}>
        <circle cx="6" cy="6" r="5" fill={color} />
      </svg>
    );
  };

  if (!msg || !msg.role) {
    return null;
  }

  try {
    if (msg.role === 'user') {
      return (
        <div className="message user">
          <div className="bubble user-bubble">{msg.text}</div>
        </div>
      );
    }

    if (msg.suggestions) {
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="welcome-text">{msg.answer}</div>
            <div className="suggestions">
              {msg.suggestions.map((suggestion, idx) => (
                <button 
                  key={idx} 
                  className="suggestion-btn"
                  onClick={() => onSuggestionClick(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        </div>
      );
    }

    // Trend response with formatted data
    if (msg.type === 'trend' && msg.formatted) {
      const currentData = msg.data;
      
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="status-hero">
              <div className="location-name">{msg.formatted.title}</div>
              <div className="status-badge-hero" style={{ color: getStatusColor(msg.data?.stage_category) }}>
                Status: {msg.formatted.status}
              </div>
            </div>

            {msg.trend && Array.isArray(msg.trend) && msg.trend.length > 0 && (
              <div className="chart-section">
                <h4 style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" strokeWidth="2">
                    <line x1="12" y1="20" x2="12" y2="10"></line>
                    <line x1="18" y1="20" x2="18" y2="4"></line>
                    <line x1="6" y1="20" x2="6" y2="16"></line>
                  </svg>
                  Trend Chart (Recharge vs Extraction)
                </h4>
                <ResponsiveContainer width="100%" height={240}>
                  <LineChart data={msg.trend} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis dataKey="year" stroke="#9ca3af" angle={-15} textAnchor="end" height={60} style={{ fontSize: '11px' }} />
                    <YAxis stroke="#9ca3af" label={{ value: 'MCM', angle: -90, position: 'insideLeft' }} />
                    <Tooltip contentStyle={{ background: '#1f2937', border: '1px solid #374151' }} />
                    <Legend />
                    <Line type="monotone" dataKey="recharge" stroke="#10b981" strokeWidth={2} name="Natural Recharge" />
                    <Line type="monotone" dataKey="draft" stroke="#ef4444" strokeWidth={3} name="Water Pumped" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}

            <div className="explanation-clean" style={{ marginTop: '20px' }}>
              <strong>Trend Insights:</strong>
              <ul style={{ marginTop: '8px', lineHeight: '1.8', paddingLeft: '20px' }}>
                {msg.formatted.insight.split('. ').filter(s => s.trim()).map((insight, idx) => (
                  <li key={idx} style={{ marginBottom: '4px' }}>{insight.trim()}{insight.endsWith('.') ? '' : '.'}</li>
                ))}
              </ul>
            </div>

            {/* Predictive Insight on Trend */}
            {msg.prediction && (
              <div style={{ margin: '20px 0', padding: '14px 16px', background: '#1e293b', borderRadius: '10px', borderLeft: `4px solid ${msg.prediction.color}` }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                  <span style={{ background: msg.prediction.color, color: '#fff', fontSize: '11px', fontWeight: '700', padding: '2px 8px', borderRadius: '4px' }}>{msg.prediction.label}</span>
                  <span style={{ color: '#94a3b8', fontSize: '12px' }}>Predictive Insight</span>
                </div>
                <p style={{ margin: 0, color: '#e2e8f0', fontSize: '14px', lineHeight: '1.6' }}>{msg.prediction.message}</p>
                <p style={{ margin: '6px 0 0 0', color: '#64748b', fontSize: '12px' }}>Basis: {msg.prediction.basis}</p>
              </div>
            )}

            {msg.trend && Array.isArray(msg.trend) && msg.trend.length > 0 && (
              <div className="trend-table" style={{ marginTop: '20px' }}>
                <h4>Summary Table</h4>
                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid #374151' }}>
                      <th style={{ padding: '8px', textAlign: 'left', color: '#9ca3af' }}>Year</th>
                      <th style={{ padding: '8px', textAlign: 'left', color: '#9ca3af' }}>Recharge</th>
                      <th style={{ padding: '8px', textAlign: 'left', color: '#9ca3af' }}>Extraction</th>
                      <th style={{ padding: '8px', textAlign: 'left', color: '#9ca3af' }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {msg.trend.map((item, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid #2d3748' }}>
                        <td style={{ padding: '8px', color: '#e5e7eb' }}>{item.year}</td>
                        <td style={{ padding: '8px', color: '#e5e7eb' }}>{Math.round(item.recharge)} MCM</td>
                        <td style={{ padding: '8px', color: '#e5e7eb' }}>{Math.round(item.draft)} MCM</td>
                        <td style={{ padding: '8px' }}>
                          <span style={{ color: getStatusColor(item.category) }}>
                            {getStatusIcon(item.category)} {item.category.replace('_', '-').toUpperCase()}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      );
    }

    // Comparison response with formatted data
    if (msg.type === 'compare' && msg.formatted) {
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="status-hero">
              <div className="location-name">{msg.formatted.title}</div>
            </div>

            <div style={{ margin: '20px 0' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', background: '#1f2937', borderRadius: '8px' }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid #374151' }}>
                    <th style={{ padding: '12px', textAlign: 'left', color: '#9ca3af' }}>Metric</th>
                    {msg.formatted.comparison_data.map((item, idx) => (
                      <th key={idx} style={{ padding: '12px', textAlign: 'left', color: '#9ca3af' }}>{item.district}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: '1px solid #374151' }}>
                    <td style={{ padding: '12px', color: '#9ca3af' }}>Recharge</td>
                    {msg.formatted.comparison_data.map((item, idx) => (
                      <td key={idx} style={{ padding: '12px', color: '#e5e7eb', fontWeight: 'bold' }}>{item.recharge} MCM</td>
                    ))}
                  </tr>
                  <tr style={{ borderBottom: '1px solid #374151' }}>
                    <td style={{ padding: '12px', color: '#9ca3af' }}>Extraction</td>
                    {msg.formatted.comparison_data.map((item, idx) => (
                      <td key={idx} style={{ padding: '12px', color: '#e5e7eb', fontWeight: 'bold' }}>{item.extraction} MCM</td>
                    ))}
                  </tr>
                  <tr style={{ borderBottom: '1px solid #374151' }}>
                    <td style={{ padding: '12px', color: '#9ca3af' }}>Usage</td>
                    {msg.formatted.comparison_data.map((item, idx) => (
                      <td key={idx} style={{ padding: '12px', color: '#e5e7eb', fontWeight: 'bold' }}>{item.usage}</td>
                    ))}
                  </tr>
                  <tr>
                    <td style={{ padding: '12px', color: '#9ca3af' }}>Status</td>
                    {msg.formatted.comparison_data.map((item, idx) => (
                      <td key={idx} style={{ padding: '12px' }}>{item.status}</td>
                    ))}
                  </tr>
                </tbody>
              </table>
            </div>

            <div style={{ margin: '20px 0' }}>
              <h4 style={{ color: '#9ca3af', margin: '0 0 12px 0', fontSize: '14px' }}>Extraction Comparison</h4>
              {msg.formatted.comparison_data.map((item, idx) => {
                const maxExtraction = Math.max(...msg.formatted.comparison_data.map(d => d.extraction));
                const barWidth = (item.extraction / maxExtraction) * 100;
                const usageNum = parseInt(item.usage);
                const barColor = usageNum > 100 ? '#ef4444' : usageNum > 90 ? '#f59e0b' : '#10b981';
                return (
                  <div key={idx} style={{ marginBottom: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ color: '#e5e7eb', fontSize: '14px', minWidth: '120px', fontWeight: 'bold' }}>{item.district}</span>
                      <div style={{ flex: 1, background: '#0f172a', borderRadius: '4px', height: '28px', position: 'relative', overflow: 'hidden', marginLeft: '10px', border: '1px solid #374151' }}>
                        <div style={{ 
                          width: `${barWidth}%`, 
                          height: '100%', 
                          background: barColor,
                          transition: 'width 1s ease',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'flex-end',
                          paddingRight: '10px'
                        }}>
                          <span style={{ color: 'white', fontSize: '13px', fontWeight: 'bold' }}>{item.extraction} MCM ({item.usage})</span>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="explanation-clean" style={{ marginTop: '15px', padding: '12px', background: '#334155', borderRadius: '8px' }}>
              <strong>Insight:</strong> {msg.formatted.insight}
            </div>
          </div>
        </div>
      );
    }

    // List response with formatted data
    if (msg.type === 'list') {
      console.log('=== LIST MESSAGE ===');
      console.log('msg.formatted:', msg.formatted);
      console.log('ranked_districts:', msg.formatted?.ranked_districts);
      
      // Determine color scheme based on category
      const getCategoryColor = () => {
        const title = msg.formatted?.title?.toLowerCase() || '';
        if (title.includes('over-exploited')) return { primary: '#ef4444', secondary: '#dc2626' };
        if (title.includes('critical')) return { primary: '#f97316', secondary: '#ea580c' };
        if (title.includes('semi-critical')) return { primary: '#f59e0b', secondary: '#d97706' };
        if (title.includes('safe')) return { primary: '#10b981', secondary: '#059669' };
        return { primary: '#6b7280', secondary: '#4b5563' };
      };
      
      const colors = getCategoryColor();
      const isStressed = msg.formatted?.title?.toLowerCase().includes('over-exploited');
      
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="status-hero">
              <div className="location-name">{msg.formatted?.title || msg.answer || 'Districts List'}</div>
            </div>

            {msg.formatted?.explanation && (
              <div style={{ marginTop: '15px', marginBottom: '15px', color: '#e5e7eb' }}>
                {msg.formatted.explanation}
              </div>
            )}

            {msg.formatted?.total_districts && (
              <div style={{ marginTop: '15px', color: '#9ca3af', fontSize: '14px', display: 'flex', gap: '20px' }}>
                <span>Total districts: <strong style={{ color: '#e5e7eb' }}>{msg.formatted.total_districts}</strong></span>
                <span>Total taluks: <strong style={{ color: '#e5e7eb' }}>{msg.formatted.total_taluks}</strong></span>
              </div>
            )}

            {msg.formatted?.total_taluks > 0 && (
              <div style={{ margin: '15px 0', padding: '18px', background: '#1f2937', borderRadius: '8px', borderLeft: `4px solid ${colors.primary}` }}>
                <strong style={{ color: colors.primary, fontSize: '16px' }}>Tamil Nadu Groundwater Status</strong>
                <div style={{ marginTop: '15px', background: '#0f172a', borderRadius: '6px', height: '32px', position: 'relative', overflow: 'hidden', border: '1px solid #374151' }}>
                  <div style={{ 
                    width: `${Math.round((msg.formatted.total_taluks / 385) * 100)}%`, 
                    height: '100%', 
                    background: `linear-gradient(90deg, ${colors.primary}, ${colors.secondary})`,
                    transition: 'width 1s ease',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'flex-end',
                    paddingRight: '10px',
                    boxShadow: `0 0 10px ${colors.primary}80`
                  }}>
                    <span style={{ color: 'white', fontSize: '14px', fontWeight: 'bold' }}>{Math.round((msg.formatted.total_taluks / 385) * 100)}% of state</span>
                  </div>
                </div>
                <div style={{ marginTop: '12px', display: 'flex', justifyContent: 'space-between', fontSize: '14px' }}>
                  <div style={{ color: colors.primary }}>
                    <strong>{msg.formatted?.title?.split(' ')[0]} taluks:</strong> {msg.formatted.total_taluks}
                  </div>
                  <div style={{ color: '#9ca3af' }}>
                    <strong>Other taluks:</strong> {385 - msg.formatted.total_taluks}
                  </div>
                </div>
              </div>
            )}

            {msg.formatted?.ranked_districts && msg.formatted.ranked_districts.length > 0 && (
              <div style={{ margin: '20px 0' }}>
                <h4 style={{ color: colors.primary, margin: '0 0 12px 0', fontSize: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill={colors.primary}>
                    <circle cx="12" cy="12" r="10" />
                    <path d="M12 8v4m0 4h.01" stroke="white" strokeWidth="2" strokeLinecap="round"/>
                  </svg>
                  District Rankings
                </h4>
                <table style={{ width: '100%', borderCollapse: 'collapse', background: '#1f2937', borderRadius: '8px' }}>
                  <thead>
                    <tr style={{ borderBottom: '2px solid #374151' }}>
                      <th style={{ padding: '10px', textAlign: 'left', color: '#9ca3af' }}>Rank</th>
                      <th style={{ padding: '10px', textAlign: 'left', color: '#9ca3af' }}>District</th>
                      <th style={{ padding: '10px', textAlign: 'left', color: '#9ca3af' }}>Taluks Affected</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(showAllDistricts ? msg.formatted.ranked_districts : msg.formatted.ranked_districts.slice(0, 5)).map((item, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid #374151' }}>
                        <td style={{ padding: '10px', color: '#e5e7eb', fontWeight: 'bold' }}>{idx + 1}</td>
                        <td style={{ padding: '10px', color: '#e5e7eb' }}>{item.district.charAt(0) + item.district.slice(1).toLowerCase()}</td>
                        <td style={{ padding: '10px', color: '#e5e7eb' }}>{item.count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                
                {msg.formatted.ranked_districts.length > 5 && (
                  <div style={{ marginTop: '15px', textAlign: 'center' }}>
                    <button 
                      onClick={() => setShowAllDistricts(!showAllDistricts)}
                      style={{
                        padding: '10px 20px',
                        background: '#334155',
                        color: '#38bdf8',
                        border: '1px solid #38bdf8',
                        borderRadius: '8px',
                        cursor: 'pointer',
                        fontSize: '14px'
                      }}
                    >
                      {showAllDistricts ? 'Show Top 5' : `Show All ${msg.formatted.ranked_districts.length} Districts`}
                    </button>
                  </div>
                )}
              </div>
            )}

            {msg.formatted?.insight && (
              <div style={{ marginTop: '15px', padding: '12px', background: '#334155', borderRadius: '8px', color: '#e5e7eb' }}>
                <strong>Insight:</strong> {msg.formatted.insight}
              </div>
            )}

            {msg.formatted?.ranked_districts && msg.formatted.ranked_districts.length >= 2 && (
              <div style={{ marginTop: '20px' }}>
                <p style={{ color: '#9ca3af', fontSize: '14px', marginBottom: '10px' }}>Suggested questions:</p>
                <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                  <button 
                    onClick={() => onSuggestionClick && onSuggestionClick(`Compare ${msg.formatted.ranked_districts[0].district.charAt(0) + msg.formatted.ranked_districts[0].district.slice(1).toLowerCase()} and ${msg.formatted.ranked_districts[1].district.charAt(0) + msg.formatted.ranked_districts[1].district.slice(1).toLowerCase()}`)}
                    style={{
                      padding: '10px 20px',
                      background: '#334155',
                      color: '#38bdf8',
                      border: '1px solid #38bdf8',
                      borderRadius: '8px',
                      cursor: 'pointer',
                      fontSize: '14px'
                    }}
                  >
                    Compare {msg.formatted.ranked_districts[0].district.charAt(0) + msg.formatted.ranked_districts[0].district.slice(1).toLowerCase()} and {msg.formatted.ranked_districts[1].district.charAt(0) + msg.formatted.ranked_districts[1].district.slice(1).toLowerCase()}
                  </button>
                  <button 
                    onClick={() => onSuggestionClick && onSuggestionClick(`Status of ${msg.formatted.ranked_districts[0].district.charAt(0) + msg.formatted.ranked_districts[0].district.slice(1).toLowerCase()}`)}
                    style={{
                      padding: '10px 20px',
                      background: '#334155',
                      color: '#38bdf8',
                      border: '1px solid #38bdf8',
                      borderRadius: '8px',
                      cursor: 'pointer',
                      fontSize: '14px'
                    }}
                  >
                    Status of {msg.formatted.ranked_districts[0].district.charAt(0) + msg.formatted.ranked_districts[0].district.slice(1).toLowerCase()}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      );
    }

    // Simple text response (for errors or help)
    if (msg.type === 'error' || msg.type === 'help' || (!msg.data && !msg.trend && !msg.formatted)) {
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="explanation-clean" style={{ whiteSpace: 'pre-line' }}>
              {msg.answer || msg.text || 'No response'}
            </div>
            {msg.suggestions_list && msg.suggestions_list.length > 0 && (
              <div style={{ marginTop: '16px' }}>
                <p style={{ color: '#9ca3af', fontSize: '13px', marginBottom: '10px' }}>Did you mean one of these?</p>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {msg.suggestions_list.map((s, idx) => (
                    <button
                      key={idx}
                      onClick={() => onSuggestionClick && onSuggestionClick(`Status of ${s}`)}
                      style={{
                        padding: '8px 16px',
                        background: '#1e293b',
                        color: '#38bdf8',
                        border: '1px solid #38bdf8',
                        borderRadius: '20px',
                        cursor: 'pointer',
                        fontSize: '13px'
                      }}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      );
    }

    const getYearData = () => {
      if (!msg.trend || !Array.isArray(msg.trend) || msg.trend.length === 0) return msg.data;
      const yearData = msg.trend.find(t => t.year === selectedYear);
      return yearData || msg.data;
    };

    const currentData = getYearData();

    // Safety check for currentData
    if (!currentData) {
      return (
        <div className="message assistant">
          <div className="bubble assistant-bubble">
            <div className="explanation-clean">
              {msg.answer || msg.text || 'Unable to display data'}
            </div>
          </div>
        </div>
      );
    }

    return (
      <div className="message assistant">
        <div className="bubble assistant-bubble">
          
          {msg.data && msg.data.location && (
            <div className="status-hero">
              <div className="location-name">{msg.data.location}</div>
              <div className="status-badge-hero" style={{ color: getStatusColor(msg.data.stage_category) }}>
                {getStatusIcon(msg.data.stage_category)} {msg.data.stage_category?.replace('_', ' ').toUpperCase()}
              </div>
            </div>
          )}

          {currentData && currentData.recharge && currentData.draft && (
            <div className="chart-section">
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" strokeWidth="2">
                  <circle cx="12" cy="12" r="10"></circle>
                  <path d="M12 6v6l4 2"></path>
                </svg>
                Groundwater Use
              </h4>
              <div className="gauge-container">
                <div style={{ position: 'relative', width: '160px', height: '160px' }}>
                  <svg width="160" height="160" viewBox="0 0 160 160" className="circular-gauge">
                    <circle
                      cx="80"
                      cy="80"
                      r="70"
                      fill="none"
                      stroke="#1f2937"
                      strokeWidth="12"
                    />
                    <circle
                      cx="80"
                      cy="80"
                      r="70"
                      fill="none"
                      stroke={
                        Math.round((currentData.draft / currentData.recharge) * 100) <= 70
                          ? '#10b981'
                          : Math.round((currentData.draft / currentData.recharge) * 100) <= 100
                          ? '#f59e0b'
                          : '#ef4444'
                      }
                      strokeWidth="12"
                      strokeDasharray={`${Math.min((currentData.draft / currentData.recharge) * 100, 150) * 4.4} 440`}
                      strokeLinecap="round"
                      transform="rotate(-90 80 80)"
                      style={{ transition: 'stroke-dasharray 1s ease' }}
                    />
                  </svg>
                  <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', textAlign: 'center' }}>
                    <div style={{ fontSize: '32px', fontWeight: '700', color: '#e5e7eb', lineHeight: '1' }}>
                      {Math.round((currentData.draft / currentData.recharge) * 100)}%
                    </div>
                    <div style={{ fontSize: '12px', color: '#9ca3af', marginTop: '4px' }}>
                      Usage
                    </div>
                  </div>
                </div>
                
                <div className="gauge-data">
                  <div className="gauge-row">
                    <span className="gauge-label">Recharge Limit:</span>
                    <span className="gauge-value">{Math.round(currentData.recharge)} MCM</span>
                  </div>
                  <div className="gauge-row">
                    <span className="gauge-label">Extraction:</span>
                    <span className="gauge-value">{Math.round(currentData.draft)} MCM</span>
                  </div>
                </div>
                
                <div className="gauge-interpretation">
                  {currentData.draft > currentData.recharge ? (
                    <p>Groundwater usage is {Math.round((currentData.draft / currentData.recharge) * 100)}% of the safe recharge limit. This means extraction exceeds the natural recharge of groundwater.</p>
                  ) : (
                    <p>Groundwater usage is within safe limits. Current extraction is below the natural recharge level.</p>
                  )}
                </div>
              </div>
            </div>
          )}

          <div className="explanation-clean">
            {msg.answer}
          </div>

          {/* Calculation Transparency */}
          {msg.debug?.calculation && (
            <div style={{ margin: '0 0 20px 0', padding: '10px 14px', background: '#0f172a', border: '1px solid #334155', borderRadius: '8px', fontSize: '13px', color: '#64748b' }}>
              <strong style={{ color: '#475569' }}>How this is calculated: </strong>{msg.debug.calculation}
            </div>
          )}

          {/* Predictive Insight */}
          {msg.prediction && (
            <div style={{ margin: '0 0 20px 0', padding: '14px 16px', background: '#1e293b', borderRadius: '10px', borderLeft: `4px solid ${msg.prediction.color}` }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                <span style={{ background: msg.prediction.color, color: '#fff', fontSize: '11px', fontWeight: '700', padding: '2px 8px', borderRadius: '4px' }}>{msg.prediction.label}</span>
                <span style={{ color: '#94a3b8', fontSize: '12px' }}>Predictive Insight</span>
              </div>
              <p style={{ margin: 0, color: '#e2e8f0', fontSize: '14px', lineHeight: '1.6' }}>{msg.prediction.message}</p>
              <p style={{ margin: '6px 0 0 0', color: '#64748b', fontSize: '12px' }}>Basis: {msg.prediction.basis}</p>
            </div>
          )}

          {msg.trend && Array.isArray(msg.trend) && msg.trend.length > 1 && (
            <div className="chart-section">
              <h4>5-Year Trend</h4>
              <ResponsiveContainer width="100%" height={240}>
                <LineChart data={msg.trend} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis 
                    dataKey="year" 
                    stroke="#9ca3af" 
                    angle={-15}
                    textAnchor="end"
                    height={60}
                    style={{ fontSize: '11px' }}
                  />
                  <YAxis 
                    stroke="#9ca3af"
                    domain={[
                      (dataMin) => Math.floor(dataMin / 100) * 100 - 100,
                      (dataMax) => Math.ceil(dataMax / 100) * 100 + 100
                    ]}
                    label={{ value: 'MCM', angle: -90, position: 'insideLeft', fill: '#9ca3af', style: { fontSize: '12px' } }}
                  />
                  <Tooltip 
                    contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: '8px' }}
                    labelStyle={{ color: '#e5e7eb' }}
                  />
                  <Legend />
                  <Line 
                    type="monotone" 
                    dataKey="recharge" 
                    stroke="#10b981" 
                    strokeWidth={2}
                    strokeDasharray="5 5"
                    dot={{ fill: '#10b981', r: 4 }}
                    name="Recharge"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="draft" 
                    stroke="#ef4444" 
                    strokeWidth={3}
                    dot={{ fill: '#ef4444', r: 5 }}
                    activeDot={{ r: 7 }}
                    name="Extraction"
                  />
                </LineChart>
              </ResponsiveContainer>
              {msg.trend_summary && (
                <div className="trend-insight">
                  <strong>Insight:</strong> {msg.trend_summary}
                </div>
              )}
            </div>
          )}

          {msg.recommendations && (
            <div className="conservation-section">
              <h4>Possible Conservation Actions</h4>
              <ul>
                {msg.recommendations.actions.slice(0, 4).map((action, idx) => (
                  <li key={idx}>{action}</li>
                ))}
              </ul>
            </div>
          )}

          {msg.taluk_data && (
            <div style={{ marginTop: '25px', padding: '20px', background: '#1f2937', borderRadius: '12px' }}>
              <h4 style={{ color: '#38bdf8', margin: '0 0 15px 0', fontSize: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#38bdf8" strokeWidth="2">
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
                  <circle cx="12" cy="10" r="3"></circle>
                </svg>
                Taluk Groundwater Details ({selectedYear})
              </h4>
              {msg.taluk_data[selectedYear] && msg.taluk_data[selectedYear].taluks ? (
                <>
                  <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead>
                      <tr style={{ borderBottom: '2px solid #374151' }}>
                        <th style={{ padding: '10px', textAlign: 'left', color: '#9ca3af', fontSize: '13px' }}>Taluk</th>
                        <th style={{ padding: '10px', textAlign: 'right', color: '#9ca3af', fontSize: '13px' }}>Recharge</th>
                        <th style={{ padding: '10px', textAlign: 'right', color: '#9ca3af', fontSize: '13px' }}>Extraction</th>
                        <th style={{ padding: '10px', textAlign: 'right', color: '#9ca3af', fontSize: '13px' }}>Usage</th>
                        <th style={{ padding: '10px', textAlign: 'center', color: '#9ca3af', fontSize: '13px' }}>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(showAllTaluks ? msg.taluk_data[selectedYear].taluks : msg.taluk_data[selectedYear].taluks.slice(0, 10)).map((taluk, idx) => (
                        <tr key={idx} style={{ borderBottom: '1px solid #374151' }}>
                          <td style={{ padding: '10px', color: '#e5e7eb', fontSize: '14px' }}>{taluk.taluk}</td>
                          <td style={{ padding: '10px', textAlign: 'right', color: '#e5e7eb', fontSize: '14px' }}>{taluk.recharge} MCM</td>
                          <td style={{ padding: '10px', textAlign: 'right', color: '#e5e7eb', fontSize: '14px' }}>{taluk.extraction} MCM</td>
                          <td style={{ padding: '10px', textAlign: 'right', color: getStatusColor(taluk.status), fontWeight: 'bold', fontSize: '14px' }}>{taluk.usage}%</td>
                          <td style={{ padding: '10px', textAlign: 'center', fontSize: '14px' }}>
                            <span style={{ color: getStatusColor(taluk.status) }}>{getStatusIcon(taluk.status)}</span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {msg.taluk_data[selectedYear].total_count > 10 && (
                    <div style={{ marginTop: '15px', textAlign: 'center' }}>
                      <button 
                        onClick={() => setShowAllTaluks(!showAllTaluks)}
                        style={{
                          padding: '10px 20px',
                          background: '#334155',
                          color: '#38bdf8',
                          border: '1px solid #38bdf8',
                          borderRadius: '8px',
                          cursor: 'pointer',
                          fontSize: '14px'
                        }}
                      >
                        {showAllTaluks ? 'Show Less' : `Show All ${msg.taluk_data[selectedYear].total_count} Taluks`}
                      </button>
                    </div>
                  )}
                  <div style={{ marginTop: '15px', padding: '12px', background: '#334155', borderRadius: '8px', color: '#e5e7eb', fontSize: '14px' }}>
                    <strong>Insight:</strong> {msg.taluk_data[selectedYear].insight}
                  </div>
                </>
              ) : (
                <div style={{ color: '#9ca3af', textAlign: 'center', padding: '20px' }}>No taluk data available for {selectedYear}</div>
              )}
            </div>
          )}

          {msg.trend && Array.isArray(msg.trend) && msg.trend.length > 0 && (
            <div className="technical-section">
              <button 
                className="technical-toggle"
                onClick={() => setShowTechnical(!showTechnical)}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ display: 'inline-block', marginRight: '6px' }}>
                  <line x1="18" y1="20" x2="18" y2="10"></line>
                  <line x1="12" y1="20" x2="12" y2="4"></line>
                  <line x1="6" y1="20" x2="6" y2="14"></line>
                </svg>
                {showTechnical ? 'Hide' : 'View'} Technical Data
              </button>
              
              {showTechnical && (
                <div className="technical-content">
                  <div className="year-selector">
                    <label>Select Year:</label>
                    <select 
                      value={selectedYear} 
                      onChange={(e) => setSelectedYear(e.target.value)}
                    >
                      {msg.trend.map(item => (
                        <option key={item.year} value={item.year}>
                          {item.year}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="tech-data-grid">
                    <div className="tech-item">
                      <span>Recharge</span>
                      <strong>{currentData.recharge} MCM</strong>
                    </div>
                    <div className="tech-item">
                      <span>Extraction</span>
                      <strong>{currentData.draft} MCM</strong>
                    </div>
                    <div className="tech-item">
                      <span>Availability</span>
                      <strong>{currentData.availability} MCM</strong>
                    </div>
                    <div className="tech-item">
                      <span>Stage</span>
                      <strong>{Math.round((currentData.draft / currentData.recharge) * 100)}%</strong>
                    </div>
                    <div className="tech-item">
                      <span>Category</span>
                      <strong>{currentData.category?.replace('_', ' ').toUpperCase()}</strong>
                    </div>
                  </div>

                  <div className="trend-table" style={{ marginTop: '20px' }}>
                    <h5 style={{ margin: '0 0 12px 0', color: '#94a3b8', fontSize: '13px' }}>Historical Data</h5>
                    <table>
                      <thead>
                        <tr>
                          <th>Year</th>
                          <th>Status</th>
                          <th>Extraction</th>
                        </tr>
                      </thead>
                      <tbody>
                        {msg.trend.map((item, idx) => (
                          <tr key={idx}>
                            <td>{item.year}</td>
                            <td>
                              <span className={`mini-status status-${item.category}`}>
                                {item.category.replace('_', ' ').toUpperCase()}
                              </span>
                            </td>
                            <td>{Math.round(item.draft)} MCM</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          )}

          {msg.data && (
            <div className="followup-section">
              <p className="followup-title">You may also ask:</p>
              <div className="followup-buttons">
                <button className="followup-btn" onClick={() => onSuggestionClick && onSuggestionClick(`Show trend for ${msg.data.location}`)}>
                  Show trend for {msg.data.location}
                </button>
                <button className="followup-btn" onClick={() => onSuggestionClick && onSuggestionClick('List over-exploited districts')}>
                  List over-exploited districts
                </button>
              </div>
            </div>
          )}

        </div>
      </div>
    );
  } catch (error) {
    console.error('Message render error:', error, msg);
    return (
      <div className="message assistant">
        <div className="bubble assistant-bubble">
          <div className="explanation-clean">
            {msg.answer || 'Error displaying message'}
          </div>
        </div>
      </div>
    );
  }
}

export default Message;
