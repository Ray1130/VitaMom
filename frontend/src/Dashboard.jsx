/**
 * CHW Dashboard Component
 * Main interface for Community Health Workers to view and manage alerts
 */

import React, { useState, useEffect, useCallback } from 'react';
import './Dashboard.css';

export default function Dashboard() {
  const [alerts, setAlerts] = useState([]);
  const [mothers, setMothers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('ALL'); // Changed from 'HIGH' to 'ALL'
  const [explanations, setExplanations] = useState({}); // Cache explanations
  const [selectedAlert, setSelectedAlert] = useState(null); // For modal
  const [loadingExplanation, setLoadingExplanation] = useState(false);

  const fetchAlerts = useCallback(async () => {
    try {
      setLoading(true);
      const response = await fetch(
        `http://localhost:8000/api/alerts${filter && filter !== 'ALL' ? '?risk_level=' + filter : ''}`,
        {
          headers: { 'Content-Type': 'application/json' }
        }
      );
      const data = await response.json();
      setAlerts(data);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  const fetchMothers = useCallback(async () => {
    try {
      const response = await fetch('http://localhost:8000/api/mothers', {
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      setMothers(data);
    } catch (error) {
      console.error('Error fetching mothers:', error);
    }
  }, []);

  useEffect(() => {
    fetchAlerts();
    fetchMothers();
  }, [fetchAlerts, fetchMothers]);

  // Auto-refresh alerts and mothers list every 10 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      fetchAlerts();
      fetchMothers();
    }, 10000);
    
    return () => clearInterval(interval);
  }, [fetchAlerts, fetchMothers]);

  const handleResolveAlert = async (alertId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      if (response.ok) {
        fetchAlerts();
      }
    } catch (error) {
      console.error('Error resolving alert:', error);
    }
  };

  const fetchExplanation = async (alertId, symptoms) => {
    // Check if already cached
    if (explanations[alertId]) {
      setSelectedAlert(prev => ({ ...prev, explanation: explanations[alertId] }));
      return;
    }

    setLoadingExplanation(true);
    try {
      // Convert symptoms array to object
      const symptomObj = {
        bleeding: symptoms.includes('bleeding') ? 1 : 0,
        dizziness: symptoms.includes('dizziness') ? 1 : 0,
        fever: symptoms.includes('fever') ? 1 : 0,
        abdominal_pain: symptoms.includes('abdominal_pain') ? 1 : 0,
        headache: symptoms.includes('headache') ? 1 : 0,
        vomiting: symptoms.includes('vomiting') ? 1 : 0,
        swelling: symptoms.includes('swelling') ? 1 : 0,
        fatigue: symptoms.includes('fatigue') ? 1 : 0
      };

      const response = await fetch('http://localhost:8000/api/explainability/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(symptomObj)
      });

      if (response.ok) {
        const data = await response.json();
        setExplanations(prev => ({ ...prev, [alertId]: data }));
        setSelectedAlert(prev => ({ ...prev, explanation: data }));
      } else {
        const errorData = await response.text();
        console.error('API error:', response.status, errorData);
        setSelectedAlert(prev => ({ ...prev, explanation: { error: 'Could not fetch explanation. Please try again.' } }));
      }
    } catch (error) {
      console.error('Error fetching explanation:', error);
      setSelectedAlert(prev => ({ ...prev, explanation: { error: error.message } }));
    } finally {
      setLoadingExplanation(false);
    }
  };

  const handleViewExplanation = async (alert) => {
    setSelectedAlert(alert);
    setLoadingExplanation(true);
    // Use symptoms from alert data (already fetched from API)
    const symptomsList = alert.symptoms || [];
    console.log('Using symptoms from alert:', symptomsList);
    await fetchExplanation(alert.id, symptomsList);
  };

  const getRiskColor = (status) => {
    switch (status) {
      case 'HIGH':
        return '#d32f2f';
      case 'MEDIUM':
        return '#f57c00';
      case 'LOW':
        return '#388e3c';
      default:
        return '#757575';
    }
  };

  const handleRefreshMothers = () => {
    fetchMothers();
  };

  // Group mothers by risk level
  const mothersByRisk = mothers.reduce((acc, mother) => {
    const risk = mother.risk_level || 'UNKNOWN';
    if (!acc[risk]) acc[risk] = [];
    acc[risk].push(mother);
    return acc;
  }, {});

  return (
    <div className="dashboard-container">
      <h1>CHW Dashboard</h1>

      {/* Filter Buttons */}
      <div className="filter-section">
        <label>Filter by Risk Level:</label>
        {['HIGH', 'MEDIUM', 'LOW', 'ALL'].map((level) => (
          <button
            key={level}
            onClick={() => setFilter(level === 'ALL' ? '' : level)}
            className={`filter-btn ${filter === level || (level === 'ALL' && !filter) ? 'active' : ''}`}
          >
            {level}
          </button>
        ))}
      </div>

      {/* Mothers Overview - Categorized by Risk Level */}
      <div className="mothers-section">
        <div className="section-header">
          <h2>Registered Mothers ({mothers.length})</h2>
          <button className="refresh-btn" onClick={handleRefreshMothers} title="Refresh list">
            🔄 Refresh
          </button>
        </div>
        
        {/* Display mothers grouped by risk level */}
        {['HIGH', 'MEDIUM', 'LOW'].map(riskLevel => {
          const riskMothers = mothersByRisk[riskLevel] || [];
          if (riskMothers.length === 0) return null;
          
          return (
            <div key={riskLevel} className="risk-category-section">
              <h3 className="risk-category-title" style={{ color: getRiskColor(riskLevel) }}>
                {riskLevel} Risk ({riskMothers.length})
              </h3>
              <div className="mothers-grid">
                {riskMothers.map((mother) => (
                  <div key={mother.id} className="mother-card">
                    <div className="mother-header">
                      <h3>{mother.name}</h3>
                      <span
                        className="risk-badge"
                        style={{ backgroundColor: getRiskColor(mother.risk_level) }}
                      >
                        {(mother.current_risk_score * 100).toFixed(0)}% - {mother.risk_level}
                      </span>
                    </div>
                    <div className="mother-details">
                      <p><strong>Phone:</strong> {mother.phone}</p>
                      <p><strong>Age:</strong> {mother.age} years</p>
                      <p><strong>Weeks Pregnant:</strong> {mother.weeks_pregnant}</p>
                      <p><strong>Distance to Clinic:</strong> {mother.distance_to_clinic} km</p>
                      <p><strong>Previous Complications:</strong> {mother.previous_complications ? 'Yes' : 'No'}</p>
                      <p><strong>Registered:</strong> {new Date(mother.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
        
        {mothers.length === 0 && (
          <p className="empty-state">No mothers registered yet</p>
        )}
      </div>

      {/* Loading State */}
      {loading ? (
        <p className="loading">Loading alerts...</p>
      ) : (
        <>
          {/* Alerts Count */}
          <p className="alerts-count">
            Total alerts: {alerts.length}
          </p>

          {/* Alerts Table */}
          <table className="alerts-table">
            <thead>
              <tr>
                <th>Mother Name</th>
                <th>Risk Score</th>
                <th>Status</th>
                <th>Symptoms</th>
                <th>AI Explanation</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map((alert) => (
                <tr key={alert.id}>
                  <td>{alert.mother_name}</td>
                  <td>
                    <span
                      className="risk-badge"
                      style={{ backgroundColor: getRiskColor(alert.status) }}
                    >
                      {(alert.risk_score * 100).toFixed(0)}%
                    </span>
                  </td>
                  <td>{alert.status}</td>
                  <td>{alert.symptoms && alert.symptoms.length > 0 ? alert.symptoms.join(', ') : 'N/A'}</td>
                  <td>
                    <button
                      onClick={() => handleViewExplanation(alert)}
                      className="action-btn explain-btn"
                      title="View AI explanation"
                    >
                      💡 Explain
                    </button>
                  </td>
                  <td className="actions-cell">
                    <button
                      onClick={() => handleResolveAlert(alert.id)}
                      className="action-btn resolve-btn"
                      title="Mark as resolved"
                    >
                      ✓ Resolve
                    </button>
                    <button
                      className="action-btn assign-btn"
                      title="Assign to CHW"
                    >
                      👤 Assign
                    </button>
                    <button
                      className="action-btn refer-btn"
                      title="Refer to facility"
                    >
                      🏥 Refer
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Empty State */}
          {alerts.length === 0 && (
            <p className="empty-state">
              No alerts found for selected filter
            </p>
          )}
        </>
      )}

      {/* AI Explanation Modal */}
      {selectedAlert && (
        <div className="modal-overlay" onClick={() => setSelectedAlert(null)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>🤖 AI Explanation & Recommendations</h2>
              <button 
                className="modal-close" 
                onClick={() => setSelectedAlert(null)}
              >
                ✕
              </button>
            </div>

            <div className="modal-body">
              <div className="explanation-section">
                <h3>👤 Patient: {selectedAlert.mother_name}</h3>
                <p className="symptoms-list">
                  <strong>Symptoms:</strong> {selectedAlert.symptoms && selectedAlert.symptoms.length > 0 ? selectedAlert.symptoms.join(', ') : 'No symptoms detected'}
                </p>
                <p className="risk-info">
                  <strong>Risk Level:</strong> 
                  <span 
                    className="risk-badge-modal"
                    style={{ backgroundColor: getRiskColor(selectedAlert.status) }}
                  >
                    {selectedAlert.status} ({(selectedAlert.risk_score * 100).toFixed(0)}%)
                  </span>
                </p>
              </div>

              {loadingExplanation ? (
                <p className="loading-text">⏳ Fetching AI explanation...</p>
              ) : selectedAlert.explanation ? (
                <>
                  <div className="explanation-details">
                    <h4>📋 Clinical Analysis:</h4>
                    {selectedAlert.explanation.clinical_analysis ? (
                      <div className="explanation-box clinical-analysis">
                        <p>{selectedAlert.explanation.clinical_analysis}</p>
                      </div>
                    ) : selectedAlert.explanation.explanation && (
                      <div className="explanation-box">
                        {Object.entries(selectedAlert.explanation.explanation).map(([key, value]) => (
                          <p key={key}>
                            <strong>{key.replace(/_/g, ' ')}:</strong> {value}
                          </p>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="recommendations-section">
                    <h4>💊 Recommended Actions:</h4>
                    <ul className="recommendations-list">
                      {selectedAlert.explanation.recommendations && 
                        selectedAlert.explanation.recommendations.map((rec, idx) => (
                          <li key={idx}>{rec}</li>
                        ))}
                    </ul>
                  </div>

                  {selectedAlert.explanation.alert_required && (
                    <div className="alert-notice">
                      <strong>⚠️ Alert Required:</strong> This case requires immediate attention from healthcare provider.
                    </div>
                  )}
                </>
              ) : (
                <p className="error-text">❌ Could not fetch explanation. Please try again.</p>
              )}
            </div>

            <div className="modal-footer">
              <button 
                className="action-btn resolve-btn"
                onClick={() => {
                  handleResolveAlert(selectedAlert.id);
                  setSelectedAlert(null);
                }}
              >
                ✓ Resolve Alert
              </button>
              <button 
                className="action-btn close-btn"
                onClick={() => setSelectedAlert(null)}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
