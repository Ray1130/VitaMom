/**
 * Mother Registration Component
 * Used in IVR/USSD interface for quick mother registration
 */

import React, { useState } from 'react';
import './Register.css';

export default function Register() {
  const [formData, setFormData] = useState({
    phone: '',
    name: '',
    age: '',
    weeks_pregnant: '',
    previous_complications: false,
    distance_to_clinic: '',
    // Symptoms for risk assessment
    bleeding: false,
    dizziness: false,
    fever: false,
    abdominal_pain: false,
    headache: false,
    vomiting: false,
    swelling: false,
    fatigue: false,
    // Additional symptoms text input
    additional_symptoms: ''
  });

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');

    try {
      const response = await fetch('http://localhost:8000/api/mothers/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...formData,
          age: parseInt(formData.age),
          weeks_pregnant: parseInt(formData.weeks_pregnant),
          distance_to_clinic: parseFloat(formData.distance_to_clinic),
          // Convert boolean symptoms to int for API
          bleeding: formData.bleeding ? 1 : 0,
          dizziness: formData.dizziness ? 1 : 0,
          fever: formData.fever ? 1 : 0,
          abdominal_pain: formData.abdominal_pain ? 1 : 0,
          headache: formData.headache ? 1 : 0,
          vomiting: formData.vomiting ? 1 : 0,
          swelling: formData.swelling ? 1 : 0,
          fatigue: formData.fatigue ? 1 : 0,
          // Include additional symptoms text
          additional_symptoms: formData.additional_symptoms
        })
      });

      const data = await response.json();

      if (response.ok) {
        setMessage(
          `✓ Registration successful!\nRisk Score: ${(data.risk_score * 100).toFixed(0)}%\nStatus: ${data.status}`
        );
        setFormData({
          phone: '',
          name: '',
          age: '',
          weeks_pregnant: '',
          previous_complications: false,
          distance_to_clinic: '',
          bleeding: false,
          dizziness: false,
          fever: false,
          abdominal_pain: false,
          headache: false,
          vomiting: false,
          swelling: false,
          fatigue: false,
          additional_symptoms: ''
        });
      } else {
        setMessage(`✗ Error: ${data.detail}`);
      }
    } catch (error) {
      setMessage(`✗ Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="register-container">
      <h1>Mother Registration</h1>
      <p className="register-subtitle">
        Register for pregnancy monitoring via USSD/IVR
      </p>

      <form onSubmit={handleSubmit} className="register-form">
        {/*  className="form-group">
          <label htmlFor="phone">Phone Number</label>
          <input
            type="tel"
            id="phone"
            name="phone"
            value={formData.phone}
            onChange={handleInputChange}
            required
            placeholder="0909xxxxxxx"
          />
        </div>

        {/* Name */}
        <div className="form-group">
          <label htmlFor="name">Full Name</label>
          <input
            type="text"
            id="name"
            name="name"
            value={formData.name}
            onChange={handleInputChange}
            required
          />
        </div>

        {/* Age */}
        <div className="form-group">
          <label htmlFor="age">Age (years)</label>
          <input
            type="number"
            id="age"
            name="age"
            value={formData.age}
            onChange={handleInputChange}
            required
            min="15"
            max="50"
          />
        </div>

        {/* Weeks Pregnant */}
        <div className="form-group">
          <label htmlFor="weeks_pregnant">Weeks Pregnant</label>
          <input
            type="number"
            id="weeks_pregnant"
            name="weeks_pregnant"
            value={formData.weeks_pregnant}
            onChange={handleInputChange}
            required
            min="1"
            max="42"
          />
        </div>

        {/* Previous Complications */}
        <div className="form-group checkbox-group">
          <input
            type="checkbox"
            id="complications"
            name="previous_complications"
            checked={formData.previous_complications}
            onChange={handleInputChange}
          />
          <label htmlFor="complications">
            Previous pregnancy complications?
          </label>
        </div>

        {/* Distance */}
        <div className="form-group">
          <label htmlFor="distance_to_clinic">Distance to Clinic (km)</label>
          <input
            type="number"
            id="distance_to_clinic"
            name="distance_to_clinic"
            value={formData.distance_to_clinic}
            onChange={handleInputChange}
            required
            min="0"
            step="0.5"
          />
        </div>

        {/* Symptoms Section */}
        <div className="symptoms-section">
          <h3>Current Symptoms (for Risk Assessment)</h3>
          <p className="symptoms-subtitle">Please indicate if you are experiencing any of these symptoms:</p>

          <div className="symptoms-grid">
            {/* Bleeding */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="bleeding"
                name="bleeding"
                checked={formData.bleeding}
                onChange={handleInputChange}
              />
              <label htmlFor="bleeding">
                Vaginal bleeding
              </label>
            </div>

            {/* Dizziness */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="dizziness"
                name="dizziness"
                checked={formData.dizziness}
                onChange={handleInputChange}
              />
              <label htmlFor="dizziness">
                Dizziness/Lightheadedness
              </label>
            </div>

            {/* Fever */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="fever"
                name="fever"
                checked={formData.fever}
                onChange={handleInputChange}
              />
              <label htmlFor="fever">
                Fever/High temperature
              </label>
            </div>

            {/* Abdominal Pain */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="abdominal_pain"
                name="abdominal_pain"
                checked={formData.abdominal_pain}
                onChange={handleInputChange}
              />
              <label htmlFor="abdominal_pain">
                Abdominal/Belly pain
              </label>
            </div>

            {/* Headache */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="headache"
                name="headache"
                checked={formData.headache}
                onChange={handleInputChange}
              />
              <label htmlFor="headache">
                Severe headache
              </label>
            </div>

            {/* Vomiting */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="vomiting"
                name="vomiting"
                checked={formData.vomiting}
                onChange={handleInputChange}
              />
              <label htmlFor="vomiting">
                Nausea/Vomiting
              </label>
            </div>

            {/* Swelling */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="swelling"
                name="swelling"
                checked={formData.swelling}
                onChange={handleInputChange}
              />
              <label htmlFor="swelling">
                Hand/Foot swelling
              </label>
            </div>

            {/* Fatigue */}
            <div className="form-group checkbox-group">
              <input
                type="checkbox"
                id="fatigue"
                name="fatigue"
                checked={formData.fatigue}
                onChange={handleInputChange}
              />
              <label htmlFor="fatigue">
                Extreme fatigue
              </label>
            </div>
          </div>
        </div>

        {/* Additional Symptoms Input */}
        <div className="form-group">
          <label htmlFor="additional_symptoms">Other Symptoms (Optional)</label>
          <textarea
            id="additional_symptoms"
            name="additional_symptoms"
            value={formData.additional_symptoms}
            onChange={handleInputChange}
            placeholder="Describe any other symptoms you're experiencing that aren't listed above..."
            rows="3"
            className="symptoms-textarea"
          />
          <small className="form-help">This will help our AI provide better risk assessment and recommendations.</small>
        </div>

        {message && (
          <div className={`message ${message.startsWith('✓') ? 'success' : 'error'}`}>
            {message}
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading}
          className="submit-btn"
        >
          {loading ? 'Registering...' : 'Register'}
        </button>
      </form>
    </div>
  );
}
