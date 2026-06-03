import React, { useState, useRef } from 'react';
import axios from 'axios';
import './App.css';
import FileUploader from './components/FileUploader';
import ScanResults from './components/ScanResults';
import InfoPanel from './components/InfoPanel';

function App() {
  const [scanning, setScanning] = useState(false);
  const [results, setResults] = useState([]);
  const [error, setError] = useState(null);
  const [info, setInfo] = useState(null);

  const handleFilesSelected = async (files) => {
    if (files.length === 0) return;

    setScanning(true);
    setError(null);
    setResults([]);

    try {
      const formData = new FormData();
      
      // Use batch endpoint for multiple files, single for one file
      if (files.length === 1) {
        formData.append('file', files[0]);
        const response = await axios.post('/api/scan', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        
        if (response.data.success) {
          setResults([{
            file_name: files[0].name,
            success: true,
            result: response.data.result
          }]);
        } else {
          setError(response.data.error);
        }
      } else {
        files.forEach(file => formData.append('files', file));
        const response = await axios.post('/api/scan/batch', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        
        if (response.data.success) {
          setResults(response.data.results);
        } else {
          setError(response.data.error);
        }
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Error scanning files');
    } finally {
      setScanning(false);
    }
  };

  const fetchInfo = async () => {
    try {
      const response = await axios.get('/api/info');
      setInfo(response.data);
    } catch (err) {
      console.error('Error fetching scanner info:', err);
    }
  };

  React.useEffect(() => {
    fetchInfo();
  }, []);

  return (
    <div className="App">
      <header className="header">
        <div className="header-content">
          <h1>🔒 Meta Scanner</h1>
          <p>Professional Document Security Scanner</p>
        </div>
      </header>

      <main className="main-container">
        <div className="container">
          <FileUploader
            onFilesSelected={handleFilesSelected}
            scanning={scanning}
            disabled={scanning}
          />

          {error && (
            <div className="error-message">
              <span className="error-icon">⚠️</span>
              <div>
                <strong>Error</strong>
                <p>{error}</p>
              </div>
            </div>
          )}

          {results.length > 0 && (
            <ScanResults results={results} />
          )}

          {info && (
            <InfoPanel info={info} />
          )}
        </div>
      </main>

      <footer className="footer">
        <p>&copy; 2024 Meta Scanner. Professional Document Security Analysis.</p>
      </footer>
    </div>
  );
}

export default App;
