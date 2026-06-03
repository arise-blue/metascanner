"""
Document Scanner Module
Handles security scanning of PDF and DOCX files with AGGRESSIVE threat detection
"""

import os
import re
import json
import base64
from typing import Dict, List, Tuple
from docx import Document
from docx.oxml import parse_xml
import PyPDF2
import pdfplumber
import olefile
from xml.etree import ElementTree as ET
from config import Config


class DocumentScanner:
    """Main document scanning engine with aggressive threat detection"""
    
    def __init__(self):
        self.config = Config()
        # Enhanced patterns for aggressive detection
        self.suspicious_patterns = {
            'javascript': re.compile(r'javascript:|<script[^>]*>|</script>|onerror\s*=|onload\s*=|onclick\s*=|onmouseover\s*=|eval\s*\(|exec\s*\(|new\s+Function|setTimeout|setInterval', re.IGNORECASE),
            'macro_keywords': re.compile(r'\b(' + '|'.join(Config.MACRO_KEYWORDS) + r')\b', re.IGNORECASE),
            'suspicious_urls': re.compile(r'(https?://|ftp://)[^\s<>"\']+\.(exe|bat|cmd|scr|vbs|ps1|dll|zip|rar|7z|cab|msi|com|pif)', re.IGNORECASE),
            'obfuscation': re.compile(r'\\x[0-9a-fA-F]{2}|String\.fromCharCode|\\u[0-9a-fA-F]{4}|atob\s*\(|btoa\s*\('),
            'powershell': re.compile(r'powershell|pwsh|ps\.exe|powershell\.exe|Invoke-|IEX\s*\(', re.IGNORECASE),
            'dll_injection': re.compile(r'LoadLibrary|GetProcAddress|VirtualAllocEx|WriteProcessMemory|CreateRemoteThread|Inject', re.IGNORECASE),
            'registry_access': re.compile(r'HKEY_|RegOpenKey|RegSetValue|RegDeleteValue|WMI\.ExecQuery|Win32_Process', re.IGNORECASE),
            'file_operations': re.compile(r'CreateProcess|ShellExecute|WinExec|CreateFile|DeleteFile|CopyFile|MoveFile', re.IGNORECASE),
            'network_operations': re.compile(r'URLDownloadToFile|InternetOpen|WinINet|socket\.connect|urllib|requests\.|http\.|ftp\.|ssh://', re.IGNORECASE),
            'encoded_strings': re.compile(r'%[0-9A-Fa-f]{2}|&#[0-9]{2,4};|&#x[0-9A-Fa-f]{2,4};'),
        }
        
    def scan_document(self, file_path: str, file_type: str) -> Dict:
        """
        Main scanning function that orchestrates all security checks
        
        Args:
            file_path: Path to the document file
            file_type: Either 'pdf' or 'docx'
            
        Returns:
            Dictionary containing scan results
        """
        result = {
            'file_name': os.path.basename(file_path),
            'file_type': file_type,
            'is_clean': True,
            'verdict': 'CLEAN',
            'risk_level': 'LOW',
            'issues': [],
            'details': {}
        }
        
        try:
            if file_type.lower() == 'pdf':
                result = self._scan_pdf(file_path, result)
            elif file_type.lower() == 'docx':
                result = self._scan_docx(file_path, result)
            else:
                result['is_clean'] = False
                result['verdict'] = 'UNKNOWN_FORMAT'
                result['issues'].append('Unsupported file type')
                
        except Exception as e:
            result['is_clean'] = False
            result['verdict'] = 'SCAN_ERROR'
            result['issues'].append(f'Error during scanning: {str(e)}')
            
        # Finalize verdict based on issues found
        result = self._finalize_verdict(result)
        return result
    
    def _scan_pdf(self, file_path: str, result: Dict) -> Dict:
        """Scan PDF files for security threats with AGGRESSIVE detection"""
        try:
            issues = []
            details = {
                'has_javascript': False,
                'has_active_content': False,
                'has_embedded_files': False,
                'metadata_suspicious': False,
                'external_links': [],
                'embedded_files': [],
                'suspicious_actions': [],
                'encoded_content': False
            }
            
            # Check for JavaScript and embedded files
            with open(file_path, 'rb') as f:
                pdf_content = f.read()
                pdf_str = pdf_content.decode('utf-8', errors='ignore')
                pdf_reader = PyPDF2.PdfReader(f)
                f.seek(0)
                
                # Aggressive: Check raw PDF for suspicious objects
                if b'/JavaScript' in pdf_content or b'/JS' in pdf_content:
                    details['has_javascript'] = True
                    issues.append('❌ CRITICAL: JavaScript object detected in PDF structure')
                
                if b'/OpenAction' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ CRITICAL: Auto-execute action (OpenAction) detected')
                
                if b'/AA' in pdf_content:  # Additional actions
                    details['has_active_content'] = True
                    issues.append('❌ CRITICAL: Additional Actions (AA) detected - potential auto-execution')
                
                if b'/Launch' in pdf_content or b'/SubmitForm' in pdf_content or b'/ImportData' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ WARNING: Launch/Form submission action detected')
                
                if b'/RichMedia' in pdf_content or b'/Flash' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ WARNING: Rich media or Flash content detected')
                
                if b'/XObject' in pdf_content and b'/Subtype' in pdf_content:
                    details['has_embedded_files'] = True
                    issues.append('❌ WARNING: Embedded XObjects detected')
                
                # Check metadata
                if pdf_reader.metadata:
                    metadata_str = str(pdf_reader.metadata).lower()
                    if self.suspicious_patterns['javascript'].search(metadata_str):
                        details['metadata_suspicious'] = True
                        issues.append('❌ WARNING: Suspicious JavaScript pattern in PDF metadata')
                    
                    if self.suspicious_patterns['suspicious_urls'].search(metadata_str):
                        details['metadata_suspicious'] = True
                        issues.append('❌ WARNING: Suspicious URL in PDF metadata')
                
                # Scan all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_str = str(page)
                    
                    # JavaScript detection
                    if '/JavaScript' in page_str or '/JS' in page_str:
                        details['has_javascript'] = True
                        issues.append(f'❌ CRITICAL: JavaScript detected on Page {page_num + 1}')
                    
                    # Active content detection
                    if '/OpenAction' in page_str or '/AA' in page_str:
                        details['has_active_content'] = True
                        issues.append(f'❌ CRITICAL: Active content (OpenAction/AA) on Page {page_num + 1}')
                    
                    # Launch action
                    if '/Launch' in page_str:
                        details['has_active_content'] = True
                        issues.append(f'❌ WARNING: Launch action on Page {page_num + 1}')
                    
                    # Rich media or embeds
                    if '/RichMedia' in page_str or '/Flash' in page_str or '/EmbeddedFile' in page_str:
                        details['has_embedded_files'] = True
                        issues.append(f'❌ WARNING: Embedded/Rich content on Page {page_num + 1}')
            
            # Additional check with pdfplumber
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page_num, page in enumerate(pdf.pages):
                        # Check for links pointing to external/suspicious URLs
                        if hasattr(page, 'hyperlinks') and page.hyperlinks:
                            for link in page.hyperlinks:
                                uri = link.get('uri', '').lower()
                                
                                # Check for suspicious protocols
                                if uri.startswith('javascript:'):
                                    details['has_javascript'] = True
                                    issues.append(f'❌ CRITICAL: JavaScript URI on Page {page_num + 1}')
                                
                                if uri.startswith('file://'):
                                    issues.append(f'❌ WARNING: Local file access URI on Page {page_num + 1}')
                                
                                if self.suspicious_patterns['suspicious_urls'].search(uri):
                                    details['external_links'].append({
                                        'page': page_num + 1,
                                        'url': uri
                                    })
                                    issues.append(f'❌ WARNING: Suspicious URL on Page {page_num + 1}: {uri[:50]}...')
                                
                                if self.suspicious_patterns['powershell'].search(uri):
                                    issues.append(f'❌ CRITICAL: PowerShell command URI detected on Page {page_num + 1}')
            except:
                pass
            
            result['details'] = details
            if issues:
                result['is_clean'] = False
                result['issues'] = issues
                
        except Exception as e:
            result['issues'].append(f'PDF scanning error: {str(e)}')
            result['is_clean'] = False
            
        return result
    
    def _scan_docx(self, file_path: str, result: Dict) -> Dict:
        """Scan DOCX files for macros and embedded threats with AGGRESSIVE detection"""
        try:
            issues = []
            details = {
                'has_macros': False,
                'has_ole_objects': False,
                'has_external_links': False,
                'has_scripts': False,
                'macro_keywords_found': [],
                'relationships': [],
                'suspicious_content': []
            }
            
            # Check if file is an OLE compound document (macro-enabled DOCM or older format)
            if olefile.isOleFile(file_path):
                ole = olefile.OleFileIO(file_path)
                details['has_ole_objects'] = True
                
                # Check for VBA macro streams
                if ole.exists('Macros') or ole.exists('_VBA_PROJECT_CUTOFF') or ole.exists('VBA'):
                    details['has_macros'] = True
                    issues.append('❌ CRITICAL: VBA Macros detected - document contains executable code')
                    
                    # Try to extract and scan macro content
                    try:
                        for entry in ole.listdir():
                            entry_str = str(entry).lower()
                            if 'vba' in entry_str or 'macro' in entry_str or 'module' in entry_str:
                                try:
                                    macro_data = ole.openstream(entry).read()
                                    macro_str = macro_data.decode('utf-8', errors='ignore')
                                    
                                    # Aggressive scanning of macro content
                                    for pattern_name, pattern in self.suspicious_patterns.items():
                                        if pattern_name != 'macro_keywords':
                                            matches = pattern.findall(macro_str)
                                            if matches:
                                                issues.append(f'❌ CRITICAL: Dangerous {pattern_name.replace("_", " ")} in macro: {matches[0]}')
                                                details['suspicious_content'].append(pattern_name)
                                    
                                    # Scan for each macro keyword
                                    for keyword in Config.MACRO_KEYWORDS:
                                        if keyword.lower() in macro_str.lower():
                                            details['macro_keywords_found'].append(keyword)
                                            issues.append(f'❌ CRITICAL: Dangerous macro keyword detected: {keyword}')
                                except:
                                    pass
                    except:
                        pass
                
                ole.close()
            
            # Parse DOCX as ZIP and check relationships
            from zipfile import ZipFile, BadZipFile
            try:
                with ZipFile(file_path, 'r') as zip_file:
                    # Check document.xml for embedded content and scripts
                    if 'word/document.xml' in zip_file.namelist():
                        doc_content = zip_file.read('word/document.xml').decode('utf-8', errors='ignore')
                        
                        # Aggressive scanning of document content
                        
                        # Check for embedded files
                        if 'oleObject' in doc_content or 'embed' in doc_content.lower():
                            issues.append('❌ CRITICAL: Embedded OLE objects detected - potential malware vector')
                            details['has_ole_objects'] = True
                        
                        # Check for suspicious content
                        if self.suspicious_patterns['javascript'].search(doc_content):
                            issues.append('❌ CRITICAL: JavaScript code detected in document')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['powershell'].search(doc_content):
                            issues.append('❌ CRITICAL: PowerShell commands detected in document')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['dll_injection'].search(doc_content):
                            issues.append('❌ CRITICAL: DLL injection code detected')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['file_operations'].search(doc_content):
                            issues.append('❌ WARNING: File manipulation operations detected')
                        
                        if self.suspicious_patterns['registry_access'].search(doc_content):
                            issues.append('❌ CRITICAL: Registry access detected')
                        
                        if self.suspicious_patterns['network_operations'].search(doc_content):
                            issues.append('❌ CRITICAL: Network operations detected')
                        
                        if self.suspicious_patterns['macro_keywords'].search(doc_content):
                            details['macro_keywords_found'].extend(
                                self.suspicious_patterns['macro_keywords'].findall(doc_content)
                            )
                            issues.append(f'❌ CRITICAL: Macro-related keywords found in document content')
                        
                        # Check for encoded content
                        if self.suspicious_patterns['encoded_strings'].search(doc_content):
                            details['suspicious_content'].append('encoded_content')
                            issues.append('❌ WARNING: Encoded/obfuscated strings detected')
                    
                    # Check relationships for external connections
                    if 'word/_rels/document.xml.rels' in zip_file.namelist():
                        rels_content = zip_file.read('word/_rels/document.xml.rels').decode('utf-8', errors='ignore')
                        root = ET.fromstring(rels_content)
                        
                        for rel in root:
                            target = rel.get('Target', '')
                            rel_type = rel.get('Type', '')
                            
                            # Check for external links
                            if target.startswith('http://') or target.startswith('https://') or target.startswith('ftp://'):
                                details['has_external_links'] = True
                                details['relationships'].append({
                                    'target': target,
                                    'type': rel_type
                                })
                                
                                # Check for suspicious URLs
                                if self.suspicious_patterns['suspicious_urls'].search(target):
                                    issues.append(f'❌ CRITICAL: Suspicious external link: {target[:60]}...')
                            
                            # Check for embedded files or OLE objects
                            if 'oleObject' in rel_type or 'oleObject' in target or 'package' in rel_type.lower():
                                issues.append(f'❌ CRITICAL: OLE Object embedded: {target[:60]}...')
                                details['has_ole_objects'] = True
                    
                    # Check for content types indicating scripts
                    if '[Content_Types].xml' in zip_file.namelist():
                        content_types = zip_file.read('[Content_Types].xml').decode('utf-8', errors='ignore')
                        if 'script' in content_types.lower() or 'vbscript' in content_types.lower():
                            issues.append('❌ CRITICAL: Script content type registered in document')
                            details['has_scripts'] = True
            
            except Exception as e:
                issues.append(f'Error scanning DOCX relationships: {str(e)}')
            
            # Parse with python-docx
            try:
                doc = Document(file_path)
                
                # Scan document properties
                props = doc.core_properties
                if props and any([props.title, props.subject, props.keywords]):
                    props_str = f"{props.title or ''}{props.subject or ''}{props.keywords or ''}".lower()
                    
                    if self.suspicious_patterns['javascript'].search(props_str):
                        issues.append('❌ WARNING: Suspicious JavaScript pattern in document properties')
                    
                    if self.suspicious_patterns['powershell'].search(props_str):
                        issues.append('❌ CRITICAL: PowerShell reference in document properties')
                    
                    if self.suspicious_patterns['macro_keywords'].search(props_str):
                        issues.append('❌ WARNING: Macro keywords in document properties')
                
                # Scan paragraphs and text for suspicious content
                suspicious_count = 0
                for para in doc.paragraphs:
                    para_text = para.text.lower()
                    
                    if self.suspicious_patterns['javascript'].search(para.text):
                        suspicious_count += 1
                        if suspicious_count <= 3:  # Show first 3 occurrences
                            issues.append(f'❌ WARNING: Suspicious JavaScript-like pattern detected: "{para.text[:60]}..."')
                    
                    if self.suspicious_patterns['powershell'].search(para.text):
                        issues.append(f'❌ CRITICAL: PowerShell command detected: "{para.text[:60]}..."')
                    
                    if self.suspicious_patterns['macro_keywords'].search(para.text):
                        issues.append(f'❌ WARNING: Macro keywords in text: "{para.text[:60]}..."')
                
            except Exception as e:
                issues.append(f'Error parsing DOCX content: {str(e)}')
            
            result['details'] = details
            if issues:
                result['is_clean'] = False
                result['issues'] = issues
                
        except Exception as e:
            result['issues'].append(f'DOCX scanning error: {str(e)}')
            result['is_clean'] = False
            
        return result
    
    def _finalize_verdict(self, result: Dict) -> Dict:
        """Finalize the scan verdict based on issues found - AGGRESSIVE"""
        issue_count = len(result['issues'])
        critical_count = sum(1 for issue in result['issues'] if 'CRITICAL' in issue)
        
        # Any critical issue = DANGEROUS
        if critical_count > 0:
            result['verdict'] = 'DANGEROUS'
            result['risk_level'] = 'HIGH'
        elif issue_count >= 3:
            result['verdict'] = 'DANGEROUS'
            result['risk_level'] = 'HIGH'
        elif issue_count >= 1:
            result['verdict'] = 'RISKY'
            result['risk_level'] = 'MEDIUM'
        else:
            result['verdict'] = 'CLEAN'
            result['risk_level'] = 'LOW'
        
        result['is_clean'] = (result['verdict'] == 'CLEAN')
        return result
    
    def validate_mime_type(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate MIME type of the file
        
        Returns:
            Tuple of (is_valid, mime_type)
        """
        try:
            import magic
            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(file_path)
            is_valid = mime_type in Config.ALLOWED_MIMES
            return is_valid, mime_type
        except:
            # Fallback if magic is not available
            return self._validate_mime_fallback(file_path)
    
    def _validate_mime_fallback(self, file_path: str) -> Tuple[bool, str]:
        """Fallback MIME type validation"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            # Check PDF signature
            with open(file_path, 'rb') as f:
                header = f.read(4)
                if header == b'%PDF':
                    return True, 'application/pdf'
            return False, 'application/pdf (invalid)'
        
        elif ext == '.docx':
            # Check DOCX ZIP signature and structure
            from zipfile import ZipFile, BadZipFile
            try:
                with ZipFile(file_path, 'r') as z:
                    if 'word/document.xml' in z.namelist():
                        return True, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            except BadZipFile:
                pass
            return False, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document (invalid)'
        
        return False, 'application/octet-stream'


class DocumentValidator:
    """Validates documents before scanning"""
    
    def __init__(self):
        self.config = Config()
    
    def validate_file(self, file_path: str, filename: str) -> Tuple[bool, str]:
        """
        Validate file before scanning
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if file exists
        if not os.path.exists(file_path):
            return False, 'File not found'
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > self.config.MAX_FILE_SIZE:
            return False, f'File size exceeds limit ({self.config.MAX_FILE_SIZE / (1024*1024):.0f}MB)'
        
        if file_size == 0:
            return False, 'File is empty'
        
        # Check extension
        ext = os.path.splitext(filename)[1].lower().lstrip('.')
        if ext not in self.config.ALLOWED_EXTENSIONS:
            return False, f'File type .{ext} not allowed. Only PDF and DOCX are supported'
        
        return True, ''
    
    def scan_document(self, file_path: str, file_type: str) -> Dict:
        """
        Main scanning function that orchestrates all security checks
        
        Args:
            file_path: Path to the document file
            file_type: Either 'pdf' or 'docx'
            
        Returns:
            Dictionary containing scan results
        """
        result = {
            'file_name': os.path.basename(file_path),
            'file_type': file_type,
            'is_clean': True,
            'verdict': 'CLEAN',
            'risk_level': 'LOW',
            'issues': [],
            'details': {}
        }
        
        try:
            if file_type.lower() == 'pdf':
                result = self._scan_pdf(file_path, result)
            elif file_type.lower() == 'docx':
                result = self._scan_docx(file_path, result)
            else:
                result['is_clean'] = False
                result['verdict'] = 'UNKNOWN_FORMAT'
                result['issues'].append('Unsupported file type')
                
        except Exception as e:
            result['is_clean'] = False
            result['verdict'] = 'SCAN_ERROR'
            result['issues'].append(f'Error during scanning: {str(e)}')
            
        # Finalize verdict based on issues found
        result = self._finalize_verdict(result)
        return result
    
    def _scan_pdf(self, file_path: str, result: Dict) -> Dict:
        """Scan PDF files for security threats with AGGRESSIVE detection"""
        try:
            issues = []
            details = {
                'has_javascript': False,
                'has_active_content': False,
                'has_embedded_files': False,
                'metadata_suspicious': False,
                'external_links': [],
                'embedded_files': [],
                'suspicious_actions': [],
                'encoded_content': False
            }
            
            # Check for JavaScript and embedded files
            with open(file_path, 'rb') as f:
                pdf_content = f.read()
                pdf_str = pdf_content.decode('utf-8', errors='ignore')
                pdf_reader = PyPDF2.PdfReader(f)
                f.seek(0)
                
                # Aggressive: Check raw PDF for suspicious objects
                if b'/JavaScript' in pdf_content or b'/JS' in pdf_content:
                    details['has_javascript'] = True
                    issues.append('❌ CRITICAL: JavaScript object detected in PDF structure')
                
                if b'/OpenAction' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ CRITICAL: Auto-execute action (OpenAction) detected')
                
                if b'/AA' in pdf_content:  # Additional actions
                    details['has_active_content'] = True
                    issues.append('❌ CRITICAL: Additional Actions (AA) detected - potential auto-execution')
                
                if b'/Launch' in pdf_content or b'/SubmitForm' in pdf_content or b'/ImportData' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ WARNING: Launch/Form submission action detected')
                
                if b'/RichMedia' in pdf_content or b'/Flash' in pdf_content:
                    details['has_active_content'] = True
                    issues.append('❌ WARNING: Rich media or Flash content detected')
                
                if b'/XObject' in pdf_content and b'/Subtype' in pdf_content:
                    details['has_embedded_files'] = True
                    issues.append('❌ WARNING: Embedded XObjects detected')
                
                # Check metadata
                if pdf_reader.metadata:
                    metadata_str = str(pdf_reader.metadata).lower()
                    if self.suspicious_patterns['javascript'].search(metadata_str):
                        details['metadata_suspicious'] = True
                        issues.append('❌ WARNING: Suspicious JavaScript pattern in PDF metadata')
                    
                    if self.suspicious_patterns['suspicious_urls'].search(metadata_str):
                        details['metadata_suspicious'] = True
                        issues.append('❌ WARNING: Suspicious URL in PDF metadata')
                
                # Scan all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_str = str(page)
                    
                    # JavaScript detection
                    if '/JavaScript' in page_str or '/JS' in page_str:
                        details['has_javascript'] = True
                        issues.append(f'❌ CRITICAL: JavaScript detected on Page {page_num + 1}')
                    
                    # Active content detection
                    if '/OpenAction' in page_str or '/AA' in page_str:
                        details['has_active_content'] = True
                        issues.append(f'❌ CRITICAL: Active content (OpenAction/AA) on Page {page_num + 1}')
                    
                    # Launch action
                    if '/Launch' in page_str:
                        details['has_active_content'] = True
                        issues.append(f'❌ WARNING: Launch action on Page {page_num + 1}')
                    
                    # Rich media or embeds
                    if '/RichMedia' in page_str or '/Flash' in page_str or '/EmbeddedFile' in page_str:
                        details['has_embedded_files'] = True
                        issues.append(f'❌ WARNING: Embedded/Rich content on Page {page_num + 1}')
            
            # Additional check with pdfplumber
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page_num, page in enumerate(pdf.pages):
                        # Check for links pointing to external/suspicious URLs
                        if hasattr(page, 'hyperlinks') and page.hyperlinks:
                            for link in page.hyperlinks:
                                uri = link.get('uri', '').lower()
                                
                                # Check for suspicious protocols
                                if uri.startswith('javascript:'):
                                    details['has_javascript'] = True
                                    issues.append(f'❌ CRITICAL: JavaScript URI on Page {page_num + 1}')
                                
                                if uri.startswith('file://'):
                                    issues.append(f'❌ WARNING: Local file access URI on Page {page_num + 1}')
                                
                                if self.suspicious_patterns['suspicious_urls'].search(uri):
                                    details['external_links'].append({
                                        'page': page_num + 1,
                                        'url': uri
                                    })
                                    issues.append(f'❌ WARNING: Suspicious URL on Page {page_num + 1}: {uri[:50]}...')
                                
                                if self.suspicious_patterns['powershell'].search(uri):
                                    issues.append(f'❌ CRITICAL: PowerShell command URI detected on Page {page_num + 1}')
            except:
                pass
            
            result['details'] = details
            if issues:
                result['is_clean'] = False
                result['issues'] = issues
                
        except Exception as e:
            result['issues'].append(f'PDF scanning error: {str(e)}')
            result['is_clean'] = False
            
        return result
    
    def _scan_docx(self, file_path: str, result: Dict) -> Dict:
        """Scan DOCX files for macros and embedded threats with AGGRESSIVE detection"""
        try:
            issues = []
            details = {
                'has_macros': False,
                'has_ole_objects': False,
                'has_external_links': False,
                'has_scripts': False,
                'macro_keywords_found': [],
                'relationships': [],
                'suspicious_content': []
            }
            
            # Check if file is an OLE compound document (macro-enabled DOCM or older format)
            if olefile.isOleFile(file_path):
                ole = olefile.OleFileIO(file_path)
                details['has_ole_objects'] = True
                
                # Check for VBA macro streams
                if ole.exists('Macros') or ole.exists('_VBA_PROJECT_CUTOFF') or ole.exists('VBA'):
                    details['has_macros'] = True
                    issues.append('❌ CRITICAL: VBA Macros detected - document contains executable code')
                    
                    # Try to extract and scan macro content
                    try:
                        for entry in ole.listdir():
                            entry_str = str(entry).lower()
                            if 'vba' in entry_str or 'macro' in entry_str or 'module' in entry_str:
                                try:
                                    macro_data = ole.openstream(entry).read()
                                    macro_str = macro_data.decode('utf-8', errors='ignore')
                                    
                                    # Aggressive scanning of macro content
                                    for pattern_name, pattern in self.suspicious_patterns.items():
                                        if pattern_name != 'macro_keywords':
                                            matches = pattern.findall(macro_str)
                                            if matches:
                                                issues.append(f'❌ CRITICAL: Dangerous {pattern_name.replace("_", " ")} in macro: {matches[0]}')
                                                details['suspicious_content'].append(pattern_name)
                                    
                                    # Scan for each macro keyword
                                    for keyword in Config.MACRO_KEYWORDS:
                                        if keyword.lower() in macro_str.lower():
                                            details['macro_keywords_found'].append(keyword)
                                            issues.append(f'❌ CRITICAL: Dangerous macro keyword detected: {keyword}')
                                except:
                                    pass
                    except:
                        pass
                
                ole.close()
            
            # Parse DOCX as ZIP and check relationships
            from zipfile import ZipFile, BadZipFile
            try:
                with ZipFile(file_path, 'r') as zip_file:
                    # Check document.xml for embedded content and scripts
                    if 'word/document.xml' in zip_file.namelist():
                        doc_content = zip_file.read('word/document.xml').decode('utf-8', errors='ignore')
                        
                        # Aggressive scanning of document content
                        
                        # Check for embedded files
                        if 'oleObject' in doc_content or 'embed' in doc_content.lower():
                            issues.append('❌ CRITICAL: Embedded OLE objects detected - potential malware vector')
                            details['has_ole_objects'] = True
                        
                        # Check for suspicious content
                        if self.suspicious_patterns['javascript'].search(doc_content):
                            issues.append('❌ CRITICAL: JavaScript code detected in document')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['powershell'].search(doc_content):
                            issues.append('❌ CRITICAL: PowerShell commands detected in document')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['dll_injection'].search(doc_content):
                            issues.append('❌ CRITICAL: DLL injection code detected')
                            details['has_scripts'] = True
                        
                        if self.suspicious_patterns['file_operations'].search(doc_content):
                            issues.append('❌ WARNING: File manipulation operations detected')
                        
                        if self.suspicious_patterns['registry_access'].search(doc_content):
                            issues.append('❌ CRITICAL: Registry access detected')
                        
                        if self.suspicious_patterns['network_operations'].search(doc_content):
                            issues.append('❌ CRITICAL: Network operations detected')
                        
                        if self.suspicious_patterns['macro_keywords'].search(doc_content):
                            details['macro_keywords_found'].extend(
                                self.suspicious_patterns['macro_keywords'].findall(doc_content)
                            )
                            issues.append(f'❌ CRITICAL: Macro-related keywords found in document content')
                        
                        # Check for encoded content
                        if self.suspicious_patterns['encoded_strings'].search(doc_content):
                            details['suspicious_content'].append('encoded_content')
                            issues.append('❌ WARNING: Encoded/obfuscated strings detected')
                    
                    # Check relationships for external connections
                    if 'word/_rels/document.xml.rels' in zip_file.namelist():
                        rels_content = zip_file.read('word/_rels/document.xml.rels').decode('utf-8', errors='ignore')
                        root = ET.fromstring(rels_content)
                        
                        for rel in root:
                            target = rel.get('Target', '')
                            rel_type = rel.get('Type', '')
                            
                            # Check for external links
                            if target.startswith('http://') or target.startswith('https://') or target.startswith('ftp://'):
                                details['has_external_links'] = True
                                details['relationships'].append({
                                    'target': target,
                                    'type': rel_type
                                })
                                
                                # Check for suspicious URLs
                                if self.suspicious_patterns['suspicious_urls'].search(target):
                                    issues.append(f'❌ CRITICAL: Suspicious external link: {target[:60]}...')
                            
                            # Check for embedded files or OLE objects
                            if 'oleObject' in rel_type or 'oleObject' in target or 'package' in rel_type.lower():
                                issues.append(f'❌ CRITICAL: OLE Object embedded: {target[:60]}...')
                                details['has_ole_objects'] = True
                    
                    # Check for content types indicating scripts
                    if '[Content_Types].xml' in zip_file.namelist():
                        content_types = zip_file.read('[Content_Types].xml').decode('utf-8', errors='ignore')
                        if 'script' in content_types.lower() or 'vbscript' in content_types.lower():
                            issues.append('❌ CRITICAL: Script content type registered in document')
                            details['has_scripts'] = True
            
            except Exception as e:
                issues.append(f'Error scanning DOCX relationships: {str(e)}')
            
            # Parse with python-docx
            try:
                doc = Document(file_path)
                
                # Scan document properties
                props = doc.core_properties
                if props and any([props.title, props.subject, props.keywords]):
                    props_str = f"{props.title or ''}{props.subject or ''}{props.keywords or ''}".lower()
                    
                    if self.suspicious_patterns['javascript'].search(props_str):
                        issues.append('❌ WARNING: Suspicious JavaScript pattern in document properties')
                    
                    if self.suspicious_patterns['powershell'].search(props_str):
                        issues.append('❌ CRITICAL: PowerShell reference in document properties')
                    
                    if self.suspicious_patterns['macro_keywords'].search(props_str):
                        issues.append('❌ WARNING: Macro keywords in document properties')
                
                # Scan paragraphs and text for suspicious content
                suspicious_count = 0
                for para in doc.paragraphs:
                    para_text = para.text.lower()
                    
                    if self.suspicious_patterns['javascript'].search(para.text):
                        suspicious_count += 1
                        if suspicious_count <= 3:  # Show first 3 occurrences
                            issues.append(f'❌ WARNING: Suspicious JavaScript-like pattern detected: "{para.text[:60]}..."')
                    
                    if self.suspicious_patterns['powershell'].search(para.text):
                        issues.append(f'❌ CRITICAL: PowerShell command detected: "{para.text[:60]}..."')
                    
                    if self.suspicious_patterns['macro_keywords'].search(para.text):
                        issues.append(f'❌ WARNING: Macro keywords in text: "{para.text[:60]}..."')
                
            except Exception as e:
                issues.append(f'Error parsing DOCX content: {str(e)}')
            
            result['details'] = details
            if issues:
                result['is_clean'] = False
                result['issues'] = issues
                
        except Exception as e:
            result['issues'].append(f'DOCX scanning error: {str(e)}')
            result['is_clean'] = False
            
        return result
    
    def _finalize_verdict(self, result: Dict) -> Dict:
        """Finalize the scan verdict based on issues found - AGGRESSIVE"""
        issue_count = len(result['issues'])
        critical_count = sum(1 for issue in result['issues'] if 'CRITICAL' in issue)
        
        # Any critical issue = DANGEROUS
        if critical_count > 0:
            result['verdict'] = 'DANGEROUS'
            result['risk_level'] = 'HIGH'
        elif issue_count >= 3:
            result['verdict'] = 'DANGEROUS'
            result['risk_level'] = 'HIGH'
        elif issue_count >= 1:
            result['verdict'] = 'RISKY'
            result['risk_level'] = 'MEDIUM'
        else:
            result['verdict'] = 'CLEAN'
            result['risk_level'] = 'LOW'
        
        result['is_clean'] = (result['verdict'] == 'CLEAN')
        return result
    
    def validate_mime_type(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate MIME type of the file
        
        Returns:
            Tuple of (is_valid, mime_type)
        """
        try:
            import magic
            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(file_path)
            is_valid = mime_type in Config.ALLOWED_MIMES
            return is_valid, mime_type
        except:
            # Fallback if magic is not available
            return self._validate_mime_fallback(file_path)
    
    def _validate_mime_fallback(self, file_path: str) -> Tuple[bool, str]:
        """Fallback MIME type validation"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            # Check PDF signature
            with open(file_path, 'rb') as f:
                header = f.read(4)
                if header == b'%PDF':
                    return True, 'application/pdf'
            return False, 'application/pdf (invalid)'
        
        elif ext == '.docx':
            # Check DOCX ZIP signature and structure
            from zipfile import ZipFile, BadZipFile
            try:
                with ZipFile(file_path, 'r') as z:
                    if 'word/document.xml' in z.namelist():
                        return True, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            except BadZipFile:
                pass
            return False, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document (invalid)'
        
        return False, 'application/octet-stream'


class DocumentValidator:
    """Validates documents before scanning"""
    
    def __init__(self):
        self.config = Config()
    
    def validate_file(self, file_path: str, filename: str) -> Tuple[bool, str]:
        """
        Validate file before scanning
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if file exists
        if not os.path.exists(file_path):
            return False, 'File not found'
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > self.config.MAX_FILE_SIZE:
            return False, f'File size exceeds limit ({self.config.MAX_FILE_SIZE / (1024*1024):.0f}MB)'
        
        if file_size == 0:
            return False, 'File is empty'
        
        # Check extension
        ext = os.path.splitext(filename)[1].lower().lstrip('.')
        if ext not in self.config.ALLOWED_EXTENSIONS:
            return False, f'File type .{ext} not allowed. Only PDF and DOCX are supported'
        
        return True, ''
