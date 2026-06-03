# Meta Scanner - Professional Document Security Scanner

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18+-61DAFB.svg)](https://react.dev/)
[![Code Quality: A+](https://img.shields.io/badge/code%20quality-A+-brightgreen.svg)](#)

## 🔒 Overview

**Meta Scanner** is an enterprise-grade document security analysis tool designed to detect and prevent malicious content in PDF and DOCX files. With comprehensive security checks including MIME type validation, macro detection, JavaScript analysis, and embedded object scanning, Meta Scanner provides detailed security verdicts to help users make informed decisions about document safety.

### Key Features

✨ **Comprehensive Security Analysis**
- MIME type validation with multiple verification methods
- JavaScript and active content detection in PDFs
- VBA macro scanning in Office documents
- Embedded file and OLE object detection
- External link analysis
- Metadata inspection

🎯 **User-Friendly Interface**
- Drag-and-drop file upload
- Real-time scanning progress
- Detailed security verdicts with clear recommendations
- Batch file processing capability
- Responsive design for all devices

🛡️ **Security-First Architecture**
- Server-side scanning (malicious files never executed)
- Temporary file cleanup after analysis
- Input validation and sanitization
- CORS protection
- Size limits to prevent resource exhaustion

📊 **Detailed Reporting**
- Risk level assessment (LOW, MEDIUM, HIGH)
- Issue identification with specific locations
- Macro keyword detection
- Suspicious URL identification
- File metadata analysis
- Safety recommendations

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Node.js 14+ and npm
- Git

### Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/meta-scanner.git
   cd meta-scanner
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   ```

4. **Environment Configuration**
   ```bash
   # Copy example environment file
   cp backend/.env.example backend/.env
   
   # Edit .env if needed (optional for development)
   ```

### Running the Application

**Terminal 1 - Start Backend Server:**
```bash
cd backend
python app.py
```
Backend will run on `http://localhost:5000`

**Terminal 2 - Start Frontend Dev Server:**
```bash
cd frontend
npm start
```
Frontend will open at `http://localhost:3000`

## 📋 API Documentation

### Endpoints

#### Health Check
```http
GET /api/health
```
Returns server status and version information.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": 1234567890
}
```

#### Single File Scan
```http
POST /api/scan
Content-Type: multipart/form-data
```

**Request:**
- `file`: Document file (PDF or DOCX, max 50MB)

**Response:**
```json
{
  "success": true,
  "result": {
    "file_name": "document.pdf",
    "file_type": "pdf",
    "mime_type": "application/pdf",
    "file_size": 102400,
    "uploaded_at": 1234567890,
    "is_clean": true,
    "verdict": "CLEAN",
    "risk_level": "LOW",
    "issues": [],
    "details": {
      "has_javascript": false,
      "has_active_content": false,
      "has_embedded_files": false,
      "metadata_suspicious": false,
      "external_links": [],
      "embedded_files": []
    },
    "storage_id": "uuid_filename"
  }
}
```

#### Batch File Scan
```http
POST /api/scan/batch
Content-Type: multipart/form-data
```

**Request:**
- `files`: Multiple document files

**Response:**
```json
{
  "success": true,
  "results": [
    { ... },
    { ... }
  ],
  "total_files": 2,
  "successful_scans": 2
}
```

#### Scanner Information
```http
GET /api/info
```

Returns scanner capabilities and configuration.

## 🔍 Security Analysis Details

### MIME Type Validation
- Validates file MIME type against allowed types
- Checks file signatures (magic bytes)
- ZIP structure validation for DOCX files
- PDF header verification

### PDF Scanning
- **JavaScript Detection**: Scans for `/JavaScript` and `/JS` objects
- **Active Content**: Detects `/OpenAction` and auto-execute functions
- **Embedded Files**: Identifies embedded file objects
- **Metadata Analysis**: Inspects document properties for suspicious content
- **External Links**: Analyzes hyperlinks for malicious URLs

### DOCX Scanning
- **Macro Detection**: Identifies VBA macro streams and OLE objects
- **Macro Keywords**: Scans for dangerous keywords like `CreateObject`, `Shell.Application`
- **Embedded Objects**: Detects OLE embedded files
- **Relationships**: Analyzes XML relationships for external content
- **Content Analysis**: Scans document content for suspicious patterns

### Risk Assessment
- **CLEAN**: No security issues detected (LOW RISK)
- **RISKY**: 1 potential issue detected (MEDIUM RISK)
- **DANGEROUS**: 2+ issues detected or critical threats found (HIGH RISK)

## 📁 Project Structure

```
meta-scanner/
├── backend/
│   ├── app.py                    # Flask application and routes
│   ├── document_scanner.py       # Core scanning engine
│   ├── config.py                 # Configuration settings
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variables template
│   ├── uploads/                  # Storage for clean files
│   └── temp/                     # Temporary file storage
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUploader.js   # File upload component
│   │   │   ├── ScanResults.js    # Results display component
│   │   │   └── InfoPanel.js      # Scanner info component
│   │   ├── App.js                # Main application
│   │   ├── App.css               # Application styles
│   │   ├── index.js              # React entry point
│   │   └── index.css             # Global styles
│   ├── public/
│   │   └── index.html            # HTML template
│   └── package.json              # npm dependencies
│
├── .github/
│   └── workflows/                # CI/CD workflows
│
├── README.md                     # This file
├── ARCHITECTURE.md               # Detailed architecture
└── SETUP.md                      # Setup instructions
```

## 🏗️ Architecture

### Backend Architecture
- **Flask**: Lightweight web framework for API
- **CORS**: Cross-origin request handling
- **Document Parsing**: 
  - `PyPDF2`, `pdfplumber` for PDF analysis
  - `python-docx`, `olefile` for DOCX analysis
- **Security**: Input validation, file size limits, temporary file cleanup

### Frontend Architecture
- **React 18**: Modern UI with hooks
- **Axios**: HTTP client for API communication
- **CSS3**: Responsive design with flexbox and grid
- **Component-based**: Modular, reusable components

## 🧪 Testing

Run backend tests:
```bash
cd backend
python -m pytest tests/
```

Run frontend tests:
```bash
cd frontend
npm test
```

## 📦 Dependencies

### Backend
- Flask 2.3.3
- python-docx 0.8.11
- PyPDF2 3.0.1
- pdfplumber 0.9.0
- olefile 0.47
- python-magic 0.4.27

### Frontend
- React 18.2.0
- Axios 1.4.0
- React Scripts 5.0.1

## 🔐 Security Considerations

1. **File Upload Security**
   - Maximum file size: 50MB
   - Allowed formats: PDF, DOCX only
   - Files stored in isolated directories
   - Temporary files cleaned up after scanning

2. **Content Analysis**
   - No execution of code/macros
   - Regex-based pattern matching
   - Sandboxed file parsing

3. **API Security**
   - CORS configured
   - Input validation on all endpoints
   - Error handling without information leakage

4. **Best Practices**
   - HTTPS recommended in production
   - Rate limiting recommended
   - Authentication/authorization for production

## 🚀 Deployment

### Production Deployment

1. **Backend (Gunicorn)**
   ```bash
   cd backend
   gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
   ```

2. **Frontend (Build)**
   ```bash
   cd frontend
   npm run build
   ```

3. **Environment Configuration**
   - Set `FLASK_ENV=production`
   - Enable HTTPS
   - Configure rate limiting
   - Set up monitoring and logging

### Docker Deployment (Optional)
```dockerfile
# Dockerfile for backend
FROM python:3.10-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]
```

## 📝 Configuration

Edit `backend/config.py` to customize:
- File size limits
- Allowed file types
- Dangerous keywords list
- Macro detection keywords
- Upload directories

## 🐛 Troubleshooting

**Issue: Python magic module not found**
- Install: `pip install python-magic-bin` (Windows)
- Or: `brew install libmagic` (macOS)

**Issue: Frontend can't connect to backend**
- Check backend is running on port 5000
- Verify CORS is enabled
- Check proxy setting in `frontend/package.json`

**Issue: DOCX files not scanning properly**
- Ensure `python-docx` and `olefile` are installed
- Check file is a valid DOCX (ZIP structure)

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📧 Support

For issues, questions, or suggestions, please:
- Open a GitHub Issue
- Check existing issues and discussions
- Review documentation in `ARCHITECTURE.md`

## ⭐ Acknowledgments

Built with security and usability in mind. Designed for professional use in document security workflows.

---

**Version:** 1.0.0  
**Last Updated:** May 2024  
**Status:** Production Ready ✅
