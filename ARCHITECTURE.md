# Meta Scanner - System Architecture

## Overview

Meta Scanner is a full-stack web application consisting of a Python Flask backend and React frontend for analyzing document security threats.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Browser                           │
│                     (React Frontend)                            │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  FileUploader │ ScanResults │ InfoPanel (Components)      │  │
│  │  ────────────────────────────────────────────────────────│  │
│  │  - Drag & Drop │ - Risk Assessment │ - Feature List      │  │
│  │  - File Input  │ - Issue Details   │ - Version Info      │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              ▲                                   │
│                              │ HTTP/CORS                         │
│                              ▼                                   │
└─────────────────────────────────────────────────────────────────┘
                               ▼
        ┌────────────────────────────────────────────┐
        │      Flask Backend API Server (5000)      │
        │  ┌──────────────────────────────────────┐  │
        │  │ Routes:                              │  │
        │  │ - GET  /api/health                  │  │
        │  │ - GET  /api/info                    │  │
        │  │ - POST /api/scan                    │  │
        │  │ - POST /api/scan/batch              │  │
        │  └──────────────────────────────────────┘  │
        │           ▼                                 │
        │  ┌──────────────────────────────────────┐  │
        │  │ Document Scanner Module              │  │
        │  │  ┌────────────────────────────────┐ │  │
        │  │  │ DocumentScanner Class           │ │  │
        │  │  │ - scan_document()              │ │  │
        │  │  │ - _scan_pdf()                  │ │  │
        │  │  │ - _scan_docx()                 │ │  │
        │  │  │ - validate_mime_type()         │ │  │
        │  │  └────────────────────────────────┘ │  │
        │  │  ┌────────────────────────────────┐ │  │
        │  │  │ DocumentValidator Class         │ │  │
        │  │  │ - validate_file()              │ │  │
        │  │  └────────────────────────────────┘ │  │
        │  └──────────────────────────────────────┘  │
        │           ▼                                 │
        │  ┌──────────────────────────────────────┐  │
        │  │ Libraries:                           │  │
        │  │ - PyPDF2, pdfplumber (PDF)          │  │
        │  │ - python-docx, olefile (DOCX)       │  │
        │  │ - python-magic (MIME validation)    │  │
        │  └──────────────────────────────────────┘  │
        └────────────────────────────────────────────┘
                       ▼
        ┌────────────────────────────────────────────┐
        │      File System Storage                   │
        │  ┌────────────────┐  ┌────────────────┐   │
        │  │   uploads/     │  │   temp/        │   │
        │  │ (clean files)  │  │ (temp files)   │   │
        │  └────────────────┘  └────────────────┘   │
        └────────────────────────────────────────────┘
```

## Backend Architecture

### Layer Structure

```
┌─────────────────────────────────────────┐
│        Presentation Layer               │
│  (Flask Routes & API Endpoints)         │
├─────────────────────────────────────────┤
│        Business Logic Layer             │
│  (DocumentScanner, DocumentValidator)   │
├─────────────────────────────────────────┤
│        Integration Layer                │
│  (Document Parsing Libraries)           │
├─────────────────────────────────────────┤
│        Storage Layer                    │
│  (File System - uploads, temp)          │
└─────────────────────────────────────────┘
```

### Key Components

#### 1. Flask Application (`app.py`)
- Manages HTTP routes and requests
- Handles file uploads with validation
- Orchestrates document scanning
- Returns JSON responses with verdicts
- Error handling and status codes

**Routes:**
- `GET /api/health` - Server health check
- `GET /api/info` - Scanner information
- `POST /api/scan` - Single file scan
- `POST /api/scan/batch` - Multiple files scan

#### 2. Document Scanner (`document_scanner.py`)
- **DocumentScanner Class**: Main scanning engine
  - Orchestrates PDF/DOCX scanning
  - Performs MIME type validation
  - Generates security verdicts
  
- **DocumentValidator Class**: Pre-scan validation
  - File existence check
  - Size validation
  - Extension verification

#### 3. Configuration (`config.py`)
- Environment-specific settings
- Security parameters
- File limits and paths
- Dangerous keyword lists
- Macro detection patterns

### Security Analysis Flow

```
File Upload
    │
    ▼
┌─────────────────────┐
│ File Validation     │
│ - Exists?           │
│ - Size OK?          │
│ - Extension OK?     │
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ MIME Type Check     │
│ - Magic bytes       │
│ - File signature    │
│ - Structure verify  │
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Document Analysis   │
│ PDF or DOCX?        │
└──────────┬──────────┘
     │         │
    PDF       DOCX
     │         │
     ▼         ▼
┌────────┐  ┌──────────────┐
│PDF     │  │DOCX Scanning │
│Scan    │  │- OLE Check   │
│        │  │- Macro Scan  │
│- JS?   │  │- XML Parse   │
│- Embed?│  │- Content Scan│
│- Links?│  │- Metadata?   │
└────────┘  └──────────────┘
     │         │
     └────┬────┘
          ▼
    ┌──────────────┐
    │Threat Assess │
    │- Count Issues│
    │- Set Risk    │
    │- Generate   │
    │  Verdict    │
    └──────────────┘
          ▼
    Return Result
```

## Frontend Architecture

### Component Hierarchy

```
App
├── Header
├── Main Container
│   ├── FileUploader
│   ├── Error Display (conditional)
│   ├── ScanResults
│   │   ├── Summary Stats
│   │   └── ResultItems (per file)
│   │       └── ExpandableDetails
│   └── InfoPanel
└── Footer
```

### Component Responsibilities

#### FileUploader
- Drag-and-drop file handling
- File input selection
- Validation feedback
- Scanning state management

#### ScanResults
- Results summary statistics
- Individual file results display
- Expandable detail sections
- Risk level visualization
- Issue listings

#### InfoPanel
- Scanner capabilities display
- Supported formats list
- Feature enumeration
- Version information

### State Management Flow

```
App Component
    │
    ├── scanning: boolean
    ├── results: array
    ├── error: string
    └── info: object
         │
         └─► useEffect() ────► Fetch /api/info

handleFilesSelected()
    │
    ├─► Create FormData
    ├─► POST to /api/scan(batch)
    ├─► Set scanning = true
    ├─► Receive results
    ├─► Set results = response.data
    └─► Set scanning = false
```

## Data Flow

### Single File Scan Flow

```
1. User selects file
                │
                ▼
2. FileUploader validates (frontend)
                │
                ▼
3. FormData created with file
                │
                ▼
4. POST /api/scan → Backend
                │
                ▼
5. Backend validation
   - File exists, size OK, ext OK
                │
                ▼
6. MIME type validation
   - Check magic bytes & structure
                │
                ▼
7. Determine file type (PDF/DOCX)
                │
                ▼
8. Scan document
   - Threats detected?
   - Generate verdict
                │
                ▼
9. Result JSON created
   {
     success: true,
     result: {
       file_name, verdict, risk_level,
       is_clean, issues, details
     }
   }
                │
                ▼
10. File handling
    - If clean: move to uploads/
    - If risky: delete from temp/
                │
                ▼
11. Return result to frontend
                │
                ▼
12. Frontend displays ScanResults
    - Shows verdict badge
    - Lists issues
    - Provides recommendation
```

## Security Scanning Details

### PDF Scanning Process

```
PDF File
    │
    ├─► Open with PyPDF2
    │   ├─ Check metadata
    │   ├─ Check for /JavaScript
    │   ├─ Check for /OpenAction
    │   └─ Check for /EmbeddedFile
    │
    └─► Scan with pdfplumber
        ├─ Iterate pages
        └─ Check hyperlinks
            ├─ Validate URLs
            └─ Flag suspicious URLs

Issues Found?
    ├─ Yes ──► Set is_clean = false
    │          Add to issues list
    │
    └─ No ──► Set is_clean = true
```

### DOCX Scanning Process

```
DOCX File
    │
    ├─► Check if OLE format
    │   └─ Extract macro streams
    │       ├─ Has VBA?
    │       └─ Scan for keywords
    │
    ├─► Parse as ZIP
    │   ├─ Check document.xml
    │   │  ├─ Look for ole/embed
    │   │  ├─ Search JS patterns
    │   │  └─ Scan for keywords
    │   │
    │   └─ Parse relationships XML
    │      ├─ Extract URLs
    │      ├─ Check for external links
    │      └─ Flag suspicious ones
    │
    └─► Parse with python-docx
        ├─ Check properties
        ├─ Scan paragraph text
        └─ Look for patterns

Issues Found?
    ├─ Yes ──► Set is_clean = false
    │          Add to issues list
    │
    └─ No ──► Set is_clean = true
```

## Verdict Algorithm

```
Issue Count
    │
    ├─ 0 issues
    │   └─► CLEAN (LOW RISK)
    │
    ├─ 1 issue
    │   └─► RISKY (MEDIUM RISK)
    │
    └─ 2+ issues
        └─► DANGEROUS (HIGH RISK)
```

## Security Measures

### Input Security
- File size limit: 50MB
- Allowed extensions: PDF, DOCX only
- MIME type validation
- Filename sanitization

### Content Security
- No code execution
- Regex pattern matching only
- Sandboxed file parsing
- Automatic temp file cleanup

### API Security
- CORS configured
- Input validation on all endpoints
- Error messages don't leak system info
- Proper HTTP status codes

### Storage Security
- Temporary files in isolated directory
- Clean files in separate directory
- Automatic cleanup after scan
- File permissions restricted

## Performance Considerations

### Optimization Strategies
- Asynchronous file processing (for batch)
- Memory-efficient file reading
- Regex caching for patterns
- Efficient ZIP parsing for DOCX

### Scalability
- Stateless backend (can be load balanced)
- Database-agnostic (optional for future)
- Containerizable (Docker ready)
- Horizontal scaling capable

## Error Handling

### Backend Errors
```
400 Bad Request
- No file provided
- Invalid MIME type
- File too large

413 Request Entity Too Large
- File exceeds size limit

500 Internal Server Error
- Unexpected scanning error
- File system error
```

### Frontend Errors
- User-friendly error messages
- Error state display
- Recovery options
- Network error handling

## Deployment Architecture

### Development
```
Frontend (localhost:3000)
    ↓ (proxy)
Backend (localhost:5000)
```

### Production
```
CDN / Static Files
    ↓
React Build (frontend)
    ↓ (https)
Gunicorn/uWSGI (backend)
    ↓
File Storage
```

## Monitoring & Logging

### Recommended Additions
- Request logging
- Scan statistics tracking
- Error logging to file/service
- Performance metrics collection
- Security event logging

---

**Last Updated:** May 2024  
**Version:** 1.0.0
