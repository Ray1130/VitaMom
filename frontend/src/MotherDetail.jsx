/**
 * Mother Detail Component
 * Displays detailed information about a pregnant mother including risk assessment
 */

import React, { useState, useEffect } from 'react';

export default function MotherDetail({ motherId }) {
  const [mother, setMother] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMotherDetails();
  }, [motherId]);

  const fetchMotherDetails = async () => {
    try {
      setLoading(true);
      const response = await fetch(`/api/mothers/${motherId}`);
      const data = await response.json();
      setMother(data);
    } catch (error) {
      console.error('Error fetching mother details:', error);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (riskScore) => {
    if (riskScore >= 0.7) return '#d32f2f';
    if (riskScore >= 0.4) return '#f57c00';
    return '#388e3c';
  };

  if (loading) {
    return <div style={{ padding: '20px' }}>Loading...</div>;
  }

  if (!mother) {
    return <div style={{ padding: '20px', color: '#d32f2f' }}>Mother not found</div>;
  }

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>Mother Details</h1>

      {/* Basic Info Card */}
      <div style={{
        backgroundColor: '#f5f5f5',
        padding: '20px',
        borderRadius: '8px',
        marginBottom: '20px'
      }}>
        <h2>{mother.name}</h2>
        <div style={{ fontSize: '14px', color: '#666' }}>
          <p><strong>Age:</strong> {mother.age} years</p>
          <p><strong>Weeks Pregnant:</strong> {mother.weeks_pregnant}</p>
          <p><strong>Phone:</strong> {mother.phone || 'N/A'}</p>
        </div>
      </div>

      {/* Risk Assessment Card */}
      <div style={{
        backgroundColor: '#fff',
        border: `3px solid ${getRiskColor(mother.risk_score)}`,
        padding: '20px',
        borderRadius: '8px',
        marginBottom: '20px'
      }}>
        <h2>Risk Assessment</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
          <div style={{ fontSize: '48px', fontWeight: 'bold', color: getRiskColor(mother.risk_score) }}>
            {(mother.risk_score * 100).toFixed(0)}%
          </div>
          <div>
            <p style={{ fontSize: '18px', fontWeight: 'bold', margin: '0 0 5px 0' }}>
              {mother.status} RISK
            </p>
            <p style={{ color: '#666', margin: '0' }}>
              Last updated: Today
            </p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
        <button
          style={{
            padding: '10px 20px',
            backgroundColor: '#1976d2',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            flex: 1
          }}
        >
          Edit Profile
        </button>
        <button
          style={{
            padding: '10px 20px',
            backgroundColor: '#388e3c',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            flex: 1
          }}
        >
          Log Visit
        </button>
        <button
          style={{
            padding: '10px 20px',
            backgroundColor: '#757575',
            color: 'white',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer',
            flex: 1
          }}
        >
          View History
        </button>
      </div>

      {/* Statistics */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '15px'
      }}>
        <div style={{
          backgroundColor: '#f5f5f5',
          padding: '15px',
          borderRadius: '4px',
          textAlign: 'center'
        }}>
          <p style={{ margin: '0 0 5px 0', fontSize: '12px', color: '#666' }}>Total Visits</p>
          <p style={{ margin: '0', fontSize: '24px', fontWeight: 'bold' }}>5</p>
        </div>
        <div style={{
          backgroundColor: '#f5f5f5',
          padding: '15px',
          borderRadius: '4px',
          textAlign: 'center'
        }}>
          <p style={{ margin: '0 0 5px 0', fontSize: '12px', color: '#666' }}>Alerts</p>
          <p style={{ margin: '0', fontSize: '24px', fontWeight: 'bold', color: '#d32f2f' }}>2</p>
        </div>
      </div>
    </div>
  );
}
