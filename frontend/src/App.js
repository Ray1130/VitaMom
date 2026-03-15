import React, { useState } from 'react';
import Dashboard from './Dashboard';
import Register from './Register';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard');

  return (
    <div className="app-container">
      {/* Header/Navigation */}
      <header className="app-header">
        <div className="header-content">
          <h1>🤰 MOMCARE</h1>
          <nav className="nav-links">
            <button 
              className={`nav-btn ${currentPage === 'dashboard' ? 'active' : ''}`}
              onClick={() => setCurrentPage('dashboard')}
            >
              Dashboard
            </button>
            <button 
              className={`nav-btn ${currentPage === 'register' ? 'active' : ''}`}
              onClick={() => setCurrentPage('register')}
            >
              Register Mother
            </button>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="app-main">
        {currentPage === 'dashboard' && <Dashboard />}
        {currentPage === 'register' && <Register />}
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>&copy; 2026 MOMCARE - AI-powered Pregnancy Risk Prediction System | VitaMom Project</p>
      </footer>
    </div>
  );
}

export default App;
