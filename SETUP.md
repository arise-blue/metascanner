# Meta Scanner - Setup & Installation Guide

## Prerequisites

Before installing Meta Scanner, ensure you have:

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Node.js 14+** - [Download](https://nodejs.org/)
- **npm** (comes with Node.js)
- **Git** - [Download](https://git-scm.com/)
- **C++ Build Tools** (for python-magic on Windows)

### System Requirements

- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **RAM**: 2GB minimum (4GB recommended)
- **Disk**: 500MB free space
- **Internet**: Required for pip/npm package installation

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/meta-scanner.git
cd meta-scanner
```

### 2. Backend Setup

#### Step 2.1: Create Virtual Environment

```bash
cd backend

# On Windows:
py -m venv venv
venv\Scripts\activate

# On macOS/Linux:
python3 -m venv venv
source venv/bin/activate
```

#### Step 2.2: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**On Windows:** If python-magic fails to install:
```bash
pip install python-magic-bin
```

**On macOS:** If needed:
```bash
brew install libmagic
```

#### Step 2.3: Verify Installation

```bash
python -c "import flask; from docx import Document; import PyPDF2; print('✓ All dependencies installed')"
```

**Alternative verification (if above fails):**
```bash
# Windows:
pip list | findstr Flask

# macOS/Linux:
pip list | grep Flask
```

### 3. Frontend Setup

#### Step 3.1: Install Node Dependencies

```bash
cd ../frontend
npm install
```

#### Step 3.2: Verify Installation

```bash
npm list react react-dom
```

### 4. Environment Configuration

#### Step 4.1: Backend Environment Setup

```bash
cd backend
copy .env.example .env
# Edit .env as needed (optional for development)
```

**Optional Environment Variables:**
```
FLASK_ENV=development
FLASK_APP=app.py
FLASK_DEBUG=1
MAX_FILE_SIZE=52428800  # 50MB in bytes
UPLOAD_FOLDER=./uploads
TEMP_FOLDER=./temp
```

## Running the Application

### Development Mode

**Terminal 1 - Start Backend:**

```bash
cd backend
# Activate virtual environment if not already active
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate

python app.py
```

Expected output:
```
 * Running on http://localhost:5000
 * Debug mode: on
```

**Terminal 2 - Start Frontend:**

```bash
cd frontend
npm start
```

Expected output:
```
Compiled successfully!

You can now view meta-scanner in the browser.

  Local:            http://localhost:3000
```

Your browser should open automatically to `http://localhost:3000`.

### Project Verification

1. **Frontend loads** at `http://localhost:3000`
2. **Upload area visible** with drag-and-drop
3. **Backend info appears** at bottom
4. **Upload a test PDF or DOCX** file
5. **Scan results display** after analysis

## Docker Deployment (Optional)

### Create Backend Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads temp

# Expose port
EXPOSE 5000

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]
```

### Create Frontend Dockerfile

Create `frontend/Dockerfile`:

```dockerfile
# Build stage
FROM node:16-alpine as builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production stage
FROM node:16-alpine

WORKDIR /app

RUN npm install -g serve

COPY --from=builder /app/build ./build

EXPOSE 3000

CMD ["serve", "-s", "build", "-l", "3000"]
```

### Docker Compose (Optional)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/temp:/app/temp
    environment:
      FLASK_ENV: production

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
```

### Run with Docker Compose

```bash
docker-compose up
```

## Production Deployment

### Backend Production Setup

1. **Create production environment file:**
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env for production
   ```

2. **Install Gunicorn:**
   ```bash
   pip install gunicorn
   ```

3. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 "app:create_app('production')"
   ```

### Frontend Production Build

```bash
cd frontend
npm run build
```

Outputs to `build/` directory. Deploy to:
- Static hosting (AWS S3, Netlify, Vercel)
- Web server (Nginx, Apache)
- Same server with reverse proxy

### Nginx Configuration (Optional)

Create `nginx.conf`:

```nginx
upstream backend {
    server localhost:5000;
}

server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /var/www/meta-scanner/build;
        try_files $uri /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        client_max_body_size 50M;
    }
}
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
cd backend
pip install -r requirements.txt
```

### Issue: "Command 'python' not found"

**Solution:**
- Use `python3` instead of `python`
- Add Python to PATH (Windows)
- Or: `python -V` to verify installation

### Issue: "npm WARN deprecated"

**Solution:**
```bash
cd frontend
npm update
```

### Issue: Frontend can't connect to backend

**Causes & Solutions:**
1. Backend not running on port 5000
   ```bash
   # Start backend: python app.py
   ```

2. CORS issue
   - Check backend/app.py has CORS enabled
   - Verify proxy in frontend/package.json

3. Check network:
   ```bash
   # Open browser console and check network tab
   # Or curl backend: curl http://localhost:5000/api/health
   ```

### Issue: "Port 5000 already in use"

**Solution:**
```bash
# Find and kill process on port 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -i :5000
kill -9 <PID>

# Or use different port:
# Edit backend/app.py: app.run(port=5001)
```

### Issue: "Port 3000 already in use"

**Solution:**
```bash
# Windows:
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -i :3000
kill -9 <PID>
```

### Issue: File upload fails silently

**Solutions:**
1. Check file size (max 50MB)
2. Ensure file is PDF or DOCX
3. Check backend logs for errors
4. Verify backend is receiving request (check network tab)

### Issue: python-magic installation fails on Windows

**Solution:**
```bash
# Use python-magic-bin instead:
pip uninstall python-magic
pip install python-magic-bin
```

## Testing

### Backend Tests

```bash
cd backend
python -m pytest tests/ -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Manual Testing

1. **Health Check:**
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Scanner Info:**
   ```bash
   curl http://localhost:5000/api/info
   ```

3. **File Upload (test with sample PDF):**
   ```bash
   curl -F "file=@test.pdf" http://localhost:5000/api/scan
   ```

## System Cleanup

### Remove Virtual Environment

```bash
cd backend
# Windows:
rmdir /s venv

# macOS/Linux:
rm -rf venv
```

### Remove Node Modules

```bash
cd frontend
# Windows:
rmdir /s /q node_modules

# macOS/Linux:
rm -rf node_modules
```

### Clear Cache

```bash
# Frontend:
cd frontend
npm cache clean --force

# Remove build:
rmdir /s build  # Windows
rm -rf build    # macOS/Linux
```

## Next Steps

1. **Verify Everything Works**
   - Test file upload and scanning
   - Check results display correctly

2. **Customize Configuration** (optional)
   - Edit `backend/config.py` for security settings
   - Adjust file size limits
   - Add more file types to detection

3. **Deploy to Production**
   - Follow production deployment section above
   - Set up SSL/HTTPS
   - Configure firewall rules
   - Set up logging and monitoring

4. **Add to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Meta Scanner v1.0.0"
   git remote add origin https://github.com/yourusername/meta-scanner.git
   git push -u origin main
   ```

## Support

For issues:
1. Check this guide's troubleshooting section
2. Review application logs
3. Check GitHub Issues
4. Review ARCHITECTURE.md for technical details

---

**Last Updated:** May 2024  
**Version:** 1.0.0
