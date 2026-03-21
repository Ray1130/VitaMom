/**
 * Analytics Dashboard Component
 * Visualizes maternal health data and system statistics
 */

import React, { useState, useEffect } from 'react';
import './Analytics.css';

export default function Analytics() {
  const [statistics, setStatistics] = useState(null);
  const [riskTimeline, setRiskTimeline] = useState(null);
  const [highRiskMothers, setHighRiskMothers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalyticsData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchAnalyticsData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchAnalyticsData = async () => {
    try {
      const [statsRes, timelineRes, highRiskRes] = await Promise.all([
        fetch('http://localhost:8000/api/analytics/statistics'),
        fetch('http://localhost:8000/api/analytics/risk-timeline'),
        fetch('http://localhost:8000/api/analytics/high-risk-mothers'),
      ]);

      if (statsRes.ok) {
        const stats = await statsRes.json();
        setStatistics(stats);
      }

      if (timelineRes.ok) {
        const timeline = await timelineRes.json();
        setRiskTimeline(timeline);
      }

      if (highRiskRes.ok) {
        const highRisk = await highRiskRes.json();
        setHighRiskMothers(highRisk);
      }

      setLoading(false);
    } catch (error) {
      console.error('Error fetching analytics:', error);
      setLoading(false);
    }
  };

  if (loading) return <div className="analytics-container"><p>Loading analytics...</p></div>;
  if (!statistics) return <div className="analytics-container"><p>No data available</p></div>;

  const { summary, risk_distribution, alert_distribution, symptoms_frequency, age_distribution, gestational_weeks_distribution, top_symptoms } = statistics;

  return (
    <div className="analytics-container">
      <h1>📊 Maternal Health Analytics Dashboard</h1>

      {/* Key Metrics Row */}
      <div className="metrics-grid">
        <div className="metric-card primary">
          <div className="metric-label">Total Mothers</div>
          <div className="metric-value">{summary.total_mothers}</div>
          <div className="metric-sublabel">Registered</div>
        </div>

        <div className="metric-card urgent">
          <div className="metric-label">Active Alerts</div>
          <div className="metric-value">{summary.total_alerts}</div>
          <div className="metric-sublabel">🚨 {summary.urgent_alerts} Urgent</div>
        </div>

        <div className="metric-card highlight">
          <div className="metric-label">High Risk</div>
          <div className="metric-value">{summary.high_risk_count}</div>
          <div className="metric-sublabel">{((summary.high_risk_count / (summary.total_mothers || 1)) * 100).toFixed(1)}% of mothers</div>
        </div>

        <div className="metric-card info">
          <div className="metric-label">Avg Risk Score</div>
          <div className="metric-value">{(summary.average_risk_score * 100).toFixed(0)}%</div>
          <div className="metric-sublabel">System average</div>
        </div>

        <div className="metric-card warning">
          <div className="metric-label">Complications</div>
          <div className="metric-value">{summary.mothers_with_complications}</div>
          <div className="metric-sublabel">Previous history</div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="charts-grid">
        {/* Risk Distribution */}
        <div className="chart-card">
          <h3>Risk Distribution</h3>
          <div className="bar-chart">
            <div className="bar-item high">
              <div className="bar-label">HIGH</div>
              <div className="bar-container">
                <div
                  className="bar"
                  style={{
                    width: `${(risk_distribution.HIGH / (summary.total_mothers || 1)) * 100}%`,
                    backgroundColor: '#d32f2f',
                  }}
                >
                  <span className="bar-value">{risk_distribution.HIGH}</span>
                </div>
              </div>
            </div>
            <div className="bar-item medium">
              <div className="bar-label">MEDIUM</div>
              <div className="bar-container">
                <div
                  className="bar"
                  style={{
                    width: `${(risk_distribution.MEDIUM / (summary.total_mothers || 1)) * 100}%`,
                    backgroundColor: '#f57c00',
                  }}
                >
                  <span className="bar-value">{risk_distribution.MEDIUM}</span>
                </div>
              </div>
            </div>
            <div className="bar-item low">
              <div className="bar-label">LOW</div>
              <div className="bar-container">
                <div
                  className="bar"
                  style={{
                    width: `${(risk_distribution.LOW / (summary.total_mothers || 1)) * 100}%`,
                    backgroundColor: '#388e3c',
                  }}
                >
                  <span className="bar-value">{risk_distribution.LOW}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Gestational Age Distribution */}
        <div className="chart-card">
          <h3>Gestational Age Distribution</h3>
          <div className="pie-chart-alternative">
            {Object.entries(gestational_weeks_distribution).map(([label, value]) => (
              <div key={label} className="pie-segment">
                <div className="segment-label">{label}</div>
                <div className="segment-value">{value}</div>
                <div className="segment-bar">
                  <div
                    className="segment-fill"
                    style={{
                      width: `${(value / (summary.total_mothers || 1)) * 100}%`,
                    }}
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Symptoms & Age Distribution */}
      <div className="charts-grid">
        {/* Top Symptoms */}
        <div className="chart-card">
          <h3>🏥 Top Symptoms Reported</h3>
          <div className="symptoms-list">
            {top_symptoms.map(([symptom, count]) => (
              <div key={symptom} className="symptom-item">
                <div className="symptom-name">{symptom.replace(/_/g, ' ').toUpperCase()}</div>
                <div className="symptom-bar">
                  <div className="symptom-fill" style={{ width: `${(count / summary.total_mothers) * 100}%` }}>
                    {count}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Age Distribution */}
        <div className="chart-card">
          <h3>👩 Mother Age Distribution</h3>
          <div className="age-breakdown">
            {Object.entries(age_distribution).map(([groupLabel, count]) => (
              <div key={groupLabel} className="age-group">
                <span className="age-label">{groupLabel} years</span>
                <div className="age-bar">
                  <div
                    className="age-fill"
                    style={{
                      width: `${(count / (summary.total_mothers || 1)) * 100}%`,
                      backgroundColor: '#1976d2',
                    }}
                  >
                    <span className="age-count">{count}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* High Risk Mothers Table */}
      {highRiskMothers.length > 0 && (
        <div className="table-card">
          <h3>⚠️ High Risk Mothers - Priority Focus</h3>
          <div className="table-wrapper">
            <table className="high-risk-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Age</th>
                  <th>Weeks Pregnant</th>
                  <th>Risk Score</th>
                  <th>Prev. Complications</th>
                  <th>Clinic Distance (km)</th>
                  <th>Contact</th>
                </tr>
              </thead>
              <tbody>
                {highRiskMothers.map((mother) => (
                  <tr key={mother.id} className="risk-row high">
                    <td><strong>{mother.name}</strong></td>
                    <td>{mother.age}</td>
                    <td>{mother.weeks_pregnant}</td>
                    <td>
                      <span className="risk-badge high">
                        {(mother.risk_score * 100).toFixed(0)}%
                      </span>
                    </td>
                    <td>{mother.previous_complications ? '✓ Yes' : 'No'}</td>
                    <td>{mother.distance_to_clinic}</td>
                    <td className="phone-cell">{mother.phone}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Summary Statistics */}
      <div className="summary-card">
        <h3>📈 System Summary</h3>
        <div className="summary-grid">
          <div className="summary-item">
            <span className="summary-label">Total Alerts (Open):</span>
            <span className="summary-value">{summary.total_alerts}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">High or Medium Alerts:</span>
            <span className="summary-value">{summary.high_or_medium_alerts}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Urgent Alerts:</span>
            <span className="summary-value urgent-text">{summary.urgent_alerts}</span>
          </div>
          <div className="summary-item">
            <span className="summary-label">Mothers with Complications:</span>
            <span className="summary-value">{summary.mothers_with_complications}</span>
          </div>
        </div>
      </div>

      {/* Last Updated */}
      <div className="footer-info">
        Last updated: {new Date().toLocaleTimeString()}
        <br />
        <button onClick={fetchAnalyticsData} className="refresh-btn">🔄 Refresh Now</button>
      </div>
    </div>
  );
}
