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
  const [filter, setFilter] = useState('HIGH');

  const fetchAlerts = useCallback(async () => {
    try {
      setLoading(true);
      const response = await fetch(
        `http://localhost:8000/api/alerts${filter ? '?status=' + filter : ''}`,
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

      {/* Mothers Overview */}
      <div className="mothers-section">
        <h2>Registered Mothers ({mothers.length})</h2>
        <div className="mothers-grid">
          {mothers.map((mother) => (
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
                  <td>{alert.symptoms.join(', ')}</td>
                  <td>
                    <button
                      onClick={() => handleResolveAlert(alert.id)}
                      className="action-btn resolve-btn"
                    >
                      Resolve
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
    </div>
  );
}
