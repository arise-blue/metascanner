import React, { useState } from 'react';
import './ScanResults.css';

function ScanResults({ results }) {
  const [expandedFiles, setExpandedFiles] = useState({});

  const toggleExpand = (fileName) => {
    setExpandedFiles(prev => ({
      ...prev,
      [fileName]: !prev[fileName]
    }));
  };

  const getVerdictColor = (verdict) => {
    switch (verdict) {
      case 'CLEAN':
        return '#10b981';
      case 'RISKY':
        return '#f59e0b';
      case 'DANGEROUS':
        return '#ef4444';
      default:
        return '#6b7280';
    }
  };

  const getVerdictIcon = (verdict) => {
    switch (verdict) {
      case 'CLEAN':
        return '✓';
      case 'RISKY':
        return '⚠';
      case 'DANGEROUS':
        return '✕';
      default:
        return '?';
    }
  };

  const getRiskLevelColor = (riskLevel) => {
    switch (riskLevel) {
      case 'LOW':
        return '#10b981';
      case 'MEDIUM':
        return '#f59e0b';
      case 'HIGH':
        return '#ef4444';
      default:
        return '#6b7280';
    }
  };

  return (
    <div className="scan-results">
      <h2 className="results-title">Scan Results</h2>
      
      <div className="results-summary">
        <div className="summary-stat">
          <span className="stat-label">Total Files</span>
          <span className="stat-value">{results.length}</span>
        </div>
        <div className="summary-stat">
          <span className="stat-label">Clean</span>
          <span className="stat-value clean">
            {results.filter(r => r.result?.verdict === 'CLEAN').length}
          </span>
        </div>
        <div className="summary-stat">
          <span className="stat-label">Risky</span>
          <span className="stat-value risky">
            {results.filter(r => r.result?.verdict === 'RISKY').length}
          </span>
        </div>
        <div className="summary-stat">
          <span className="stat-label">Dangerous</span>
          <span className="stat-value dangerous">
            {results.filter(r => r.result?.verdict === 'DANGEROUS').length}
          </span>
        </div>
      </div>

      <div className="results-list">
        {results.map((item, index) => (
          <div key={index} className="result-item">
            {item.success ? (
              <>
                <div 
                  className="result-header"
                  onClick={() => toggleExpand(item.file_name)}
                >
                  <div className="result-header-left">
                    <span 
                      className="verdict-badge"
                      style={{ borderColor: getVerdictColor(item.result.verdict) }}
                    >
                      <span className="verdict-icon" style={{ color: getVerdictColor(item.result.verdict) }}>
                        {getVerdictIcon(item.result.verdict)}
                      </span>
                      <span className="verdict-text">{item.result.verdict}</span>
                    </span>
                    <div className="file-info">
                      <h4>{item.file_name}</h4>
                      <p className="file-meta">
                        {(item.result.file_size / 1024).toFixed(2)} KB • {item.result.mime_type}
                      </p>
                    </div>
                  </div>
                  <div className="result-header-right">
                    <span 
                      className="risk-badge"
                      style={{ backgroundColor: getRiskLevelColor(item.result.risk_level) }}
                    >
                      {item.result.risk_level} RISK
                    </span>
                    <span className={`expand-icon ${expandedFiles[item.file_name] ? 'expanded' : ''}`}>
                      ▼
                    </span>
                  </div>
                </div>

                {expandedFiles[item.file_name] && (
                  <div className="result-details">
                    <div className="detail-section">
                      <h5>Security Analysis</h5>
                      
                      {item.result.is_clean ? (
                        <div className="clean-message">
                          <p>✓ This document has been scanned and is safe to use.</p>
                        </div>
                      ) : (
                        <>
                          <div className="issues-list">
                            <h6>Issues Found ({item.result.issues.length}):</h6>
                            <ul>
                              {item.result.issues.map((issue, i) => (
                                <li key={i}>
                                  <span className="issue-bullet">!</span>
                                  {issue}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </>
                      )}
                    </div>

                    {item.result.details && (
                      <div className="detail-section">
                        <h5>Detection Details</h5>
                        <div className="details-grid">
                          {Object.entries(item.result.details).map(([key, value]) => {
                            if (typeof value === 'boolean') {
                              return (
                                <div key={key} className="detail-row">
                                  <span className="detail-label">{formatLabel(key)}:</span>
                                  <span className={value ? 'detail-value-found' : 'detail-value-clean'}>
                                    {value ? '✓ Found' : '✗ Not Found'}
                                  </span>
                                </div>
                              );
                            }
                            return null;
                          })}
                        </div>

                        {item.result.details.external_links?.length > 0 && (
                          <div className="links-section">
                            <h6>External Links Detected:</h6>
                            <ul className="links-list">
                              {item.result.details.external_links.map((link, i) => (
                                <li key={i}>
                                  Page {link.page}: <code>{link.url}</code>
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {item.result.details.macro_keywords_found?.length > 0 && (
                          <div className="macro-section">
                            <h6>Macro Keywords Found:</h6>
                            <div className="keywords-list">
                              {item.result.details.macro_keywords_found.map((keyword, i) => (
                                <span key={i} className="keyword-tag">{keyword}</span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    <div className="detail-section recommendation">
                      <h5>Recommendation</h5>
                      {item.result.is_clean ? (
                        <p className="recommendation-text safe">
                          ✓ File is safe to download and use. No malicious content detected.
                        </p>
                      ) : (
                        <p className="recommendation-text unsafe">
                          ✕ File contains suspicious or malicious content. 
                          {item.result.verdict === 'DANGEROUS' 
                            ? ' Do NOT open or run this file.' 
                            : ' Exercise caution when opening this file.'}
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="result-error">
                <span className="error-icon">✕</span>
                <div>
                  <h4>{item.file_name}</h4>
                  <p className="error-text">{item.error}</p>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function formatLabel(str) {
  return str
    .replace(/_/g, ' ')
    .replace(/\b\w/g, l => l.toUpperCase());
}

export default ScanResults;
