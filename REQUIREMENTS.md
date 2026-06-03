# Meta Scanner - Requirements Summary

## Backend Requirements

### Python Packages
- Flask 2.3.3 - Web framework
- python-docx 0.8.11 - DOCX parsing
- PyPDF2 3.0.1 - PDF reading
- pdfplumber 0.9.0 - PDF text extraction
- olefile 0.47 - OLE compound file handling
- python-magic 0.4.27 - MIME type detection
- Flask-CORS 4.0.0 - Cross-origin requests
- Werkzeug 2.3.7 - WSGI utilities
- gunicorn 21.2.0 - Production server

### System Requirements
- Python 3.8+
- libmagic (for python-magic)
- 2GB RAM minimum
- 500MB disk space

## Frontend Requirements

### NPM Packages
- react 18.2.0 - UI framework
- react-dom 18.2.0 - DOM rendering
- axios 1.4.0 - HTTP client
- react-scripts 5.0.1 - Build scripts

### Browser Support
- Chrome/Chromium 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development Requirements

### Optional Tools
- pytest - Backend testing
- pytest-cov - Coverage reporting
- bandit - Security linting
- flake8 - Code linting
- eslint - JavaScript linting
- Docker - Containerization
- Docker Compose - Multi-container orchestration

## Installation Commands

```bash
# Backend
pip install -r backend/requirements.txt

# Frontend
npm install --prefix frontend

# Development tools
pip install pytest pytest-cov bandit flake8
npm install --save-dev eslint
```

## Minimum File Sizes

- Python venv: ~100MB
- node_modules: ~300MB
- Docker image: ~500MB
- Total project: ~1GB (with all dependencies)

## Disk Space Requirements

- Source code: ~50MB
- Backend venv: ~100MB
- Frontend node_modules: ~300MB
- Uploads folder: Variable (50MB+ recommended)
- Temp folder: 100MB+ recommended
- Logs: Variable
- **Total: ~1GB minimum, 5GB+ recommended**

---

**Last Updated**: May 2024  
**Version**: 1.0.0
