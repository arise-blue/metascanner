# Meta Scanner - Developer Guide

## Code Quality Standards

This project follows professional development practices:

- **Code Style**: PEP 8 (Python), ESLint (JavaScript)
- **Type Safety**: Type hints throughout Python code
- **Error Handling**: Comprehensive exception handling
- **Documentation**: Clear docstrings and comments
- **Testing**: Unit tests for critical functionality

## Backend Code Structure

### Document Scanner Module

#### DocumentScanner Class

```python
class DocumentScanner:
    """
    Main document scanning engine
    
    Handles scanning of PDF and DOCX files for security threats
    """
    
    def scan_document(self, file_path: str, file_type: str) -> Dict:
        """Orchestrate full document scan"""
        
    def _scan_pdf(self, file_path: str, result: Dict) -> Dict:
        """Scan PDF for JavaScript, active content, embedded files"""
        
    def _scan_docx(self, file_path: str, result: Dict) -> Dict:
        """Scan DOCX for macros, OLE objects, external links"""
```

#### DocumentValidator Class

```python
class DocumentValidator:
    """Pre-scan validation of uploaded files"""
    
    def validate_file(self, file_path: str, filename: str) -> Tuple[bool, str]:
        """Validate file before scanning"""
```

### Flask Application Routes

```python
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""

@app.route('/api/scan', methods=['POST'])
def scan_document():
    """Single file scan endpoint"""

@app.route('/api/scan/batch', methods=['POST'])
def scan_batch():
    """Batch file scan endpoint"""
```

## Frontend Component Architecture

### App Component
Main application component managing state and data flow.

### FileUploader Component
Handles file selection and upload.

```javascript
function FileUploader({ onFilesSelected, scanning, disabled }) {
  // Drag and drop handling
  // File input management
  // Upload state display
}
```

### ScanResults Component
Displays scan results with expandable details.

```javascript
function ScanResults({ results }) {
  // Results summary
  // Individual file results
  // Expandable detail sections
}
```

### InfoPanel Component
Shows scanner capabilities and information.

```javascript
function InfoPanel({ info }) {
  // Scanner features
  // Supported formats
  // Version information
}
```

## Security Scanning Logic

### PDF Scanning
1. **Metadata Check**: Inspect document properties
2. **JavaScript Detection**: Look for `/JavaScript` and `/JS` entries
3. **Active Content**: Detect `/OpenAction` and auto-execute functions
4. **Embedded Files**: Identify `/EmbeddedFile` entries
5. **URL Analysis**: Check hyperlinks for malicious URLs

### DOCX Scanning
1. **OLE Detection**: Check if file contains OLE streams
2. **Macro Scanning**: Look for VBA macro indicators
3. **Macro Keyword Matching**: Scan for dangerous keywords
4. **XML Parsing**: Analyze document and relationship XML
5. **External Links**: Check for suspicious external references

## Adding New Security Checks

### Example: Add New Threat Detection

1. **Add pattern to config.py:**
```python
class Config:
    SUSPICIOUS_PATTERNS = {
        'new_threat': re.compile(r'pattern_to_detect', re.IGNORECASE),
    }
```

2. **Add check to scanner:**
```python
def _scan_pdf(self, file_path: str, result: Dict) -> Dict:
    # ... existing code ...
    
    if self.suspicious_patterns['new_threat'].search(content):
        issues.append('New threat detected')
        result['is_clean'] = False
```

3. **Test the change:**
```bash
# Create test file with threat
# Run: python app.py
# Upload test file
# Verify detection
```

## Testing Guidelines

### Backend Unit Tests

```python
# test_document_scanner.py
import pytest
from document_scanner import DocumentScanner

def test_pdf_javascript_detection():
    scanner = DocumentScanner()
    result = scanner.scan_document('test_malicious.pdf', 'pdf')
    assert result['is_clean'] == False
    assert 'JavaScript' in str(result['issues'])
```

### Frontend Component Tests

```javascript
// FileUploader.test.js
import { render, screen } from '@testing-library/react';
import FileUploader from './FileUploader';

test('renders upload area', () => {
  render(<FileUploader onFilesSelected={() => {}} />);
  expect(screen.getByText(/Drop Your Documents/i)).toBeInTheDocument();
});
```

## Performance Optimization

### Backend Optimizations
- Use generators for large file parsing
- Cache compiled regex patterns
- Implement async file operations for batch processing
- Consider database for results archival

### Frontend Optimizations
- Lazy load components
- Memoize expensive computations
- Optimize re-renders with React.memo
- Use code splitting for production builds

## Deployment Checklist

- [ ] Update version number in `README.md`
- [ ] Run all tests
- [ ] Update `CHANGELOG.md`
- [ ] Create production build: `npm run build`
- [ ] Test in production environment
- [ ] Update security settings in config
- [ ] Configure monitoring and logging
- [ ] Set up error tracking (e.g., Sentry)
- [ ] Create GitHub release
- [ ] Update documentation

## Security Best Practices

1. **File Handling**
   - Always validate file input
   - Use secure temporary file creation
   - Clean up temporary files after processing
   - Implement file size limits

2. **Code Security**
   - Use parameterized queries (if DB added)
   - Sanitize all user input
   - Use HTTPS in production
   - Keep dependencies updated

3. **API Security**
   - Implement rate limiting
   - Add authentication/authorization
   - Use CORS properly
   - Log security events

## Contributing

1. Create feature branch: `git checkout -b feature/name`
2. Make changes following code standards
3. Add tests for new functionality
4. Run all tests: `pytest` / `npm test`
5. Commit with clear message
6. Push and create Pull Request

---

**Last Updated:** May 2024  
**Version:** 1.0.0
