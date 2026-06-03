import React, { useState, useRef } from 'react';
import './FileUploader.css';

function FileUploader({ onFilesSelected, scanning, disabled }) {
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (disabled) return;
    setDragActive(e.type === 'dragenter' || e.type === 'dragover');
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (disabled) return;
    setDragActive(false);

    const files = Array.from(e.dataTransfer.files).filter(file => {
      const ext = file.name.split('.').pop().toLowerCase();
      return ['pdf', 'docx'].includes(ext);
    });

    if (files.length === 0) {
      alert('Please drop PDF or DOCX files only');
      return;
    }

    onFilesSelected(files);
  };

  const handleChange = (e) => {
    const files = Array.from(e.target.files);
    onFilesSelected(files);
  };

  const handleClick = () => {
    if (!disabled) {
      fileInputRef.current?.click();
    }
  };

  return (
    <div className="file-uploader-wrapper">
      <div
        className={`file-uploader ${dragActive ? 'active' : ''} ${scanning ? 'scanning' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={handleClick}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.docx"
          onChange={handleChange}
          className="file-input"
          disabled={disabled}
        />

        {scanning ? (
          <div className="upload-content scanning-state">
            <div className="spinner"></div>
            <h3>Scanning Documents...</h3>
            <p>Analyzing for security threats</p>
          </div>
        ) : (
          <div className="upload-content">
            <div className="upload-icon">📄</div>
            <h3>Drop Your Documents Here</h3>
            <p>or click to browse</p>
            <p className="file-info">
              Supported: PDF, DOCX (Max 50MB)
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default FileUploader;
