import React, { useState } from 'react';
import './InfoPanel.css';

function InfoPanel({ info }) {
  const [expanded, setExpanded] = useState(false);

  if (!info) return null;

  return (
    <div className="info-panel">
      <div 
        className="info-header"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="info-title">
          <span className="info-icon">ℹ️</span>
          <h3>{info.name}</h3>
        </div>
        <span className={`info-toggle ${expanded ? 'expanded' : ''}`}>▼</span>
      </div>

      {expanded && (
        <div className="info-content">
          <p className="info-description">{info.description}</p>

          <div className="info-section">
            <h4>Version</h4>
            <p>{info.version}</p>
          </div>

          <div className="info-section">
            <h4>Supported Formats</h4>
            <div className="format-list">
              {info.supported_formats?.map(format => (
                <span key={format} className="format-badge">{format}</span>
              ))}
            </div>
          </div>

          <div className="info-section">
            <h4>Maximum File Size</h4>
            <p>{info.max_file_size.toFixed(0)} MB</p>
          </div>

          <div className="info-section">
            <h4>Security Features</h4>
            <ul className="features-list">
              {info.features?.map((feature, index) => (
                <li key={index}>
                  <span className="feature-check">✓</span>
                  {feature}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}

export default InfoPanel;
