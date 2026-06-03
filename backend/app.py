"""
Meta Scanner - Document Security Scanner Web Application
Flask backend for document scanning and validation
"""

import os
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import time
from document_scanner import DocumentScanner, DocumentValidator
from config import config


def create_app(env='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[env])
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Create upload directories
    for folder in [app.config['UPLOAD_FOLDER'], app.config['TEMP_UPLOAD_FOLDER']]:
        os.makedirs(folder, exist_ok=True)
    
    # Initialize scanners
    scanner = DocumentScanner()
    validator = DocumentValidator()
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'version': '1.0.0',
            'timestamp': time.time()
        }), 200
    
    @app.route('/api/scan', methods=['POST'])
    def scan_document():
        """
        Main scanning endpoint
        Accepts file upload and returns security verdict
        """
        try:
            # Check if file is present
            if 'file' not in request.files:
                return jsonify({
                    'success': False,
                    'error': 'No file provided'
                }), 400
            
            file = request.files['file']
            
            if not file.filename or file.filename == '':
                return jsonify({
                    'success': False,
                    'error': 'No file selected'
                }), 400
            
            # Validate file
            filename = file.filename or 'unknown'
            temp_path = os.path.join(app.config['TEMP_UPLOAD_FOLDER'], 
                                    f"{uuid.uuid4()}_{secure_filename(filename)}")
            file.save(temp_path)
            
            is_valid, error_msg = validator.validate_file(temp_path, filename)
            if not is_valid:
                os.remove(temp_path)
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 400
            
            # Validate MIME type
            is_mime_valid, mime_type = scanner.validate_mime_type(temp_path)
            if not is_mime_valid:
                os.remove(temp_path)
                return jsonify({
                    'success': False,
                    'error': f'Invalid MIME type: {mime_type}. Expected PDF or DOCX.'
                }), 400
            
            # Determine file type
            ext = os.path.splitext(filename)[1].lower().lstrip('.')
            
            # Scan document
            result = scanner.scan_document(temp_path, ext)
            
            # Add additional metadata
            result['mime_type'] = mime_type
            result['file_size'] = os.path.getsize(temp_path)
            result['uploaded_at'] = time.time()
            
            # If clean, optionally move to permanent storage
            if result['is_clean']:
                permanent_path = os.path.join(app.config['UPLOAD_FOLDER'], 
                                            f"{uuid.uuid4()}_{secure_filename(filename)}")
                os.rename(temp_path, permanent_path)
                result['storage_id'] = os.path.basename(permanent_path)
            else:
                # Delete suspicious file
                os.remove(temp_path)
            
            return jsonify({
                'success': True,
                'result': result
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}'
            }), 500
    
    @app.route('/api/scan/batch', methods=['POST'])
    def scan_batch():
        """
        Batch scanning endpoint for multiple files
        """
        try:
            if 'files' not in request.files:
                return jsonify({
                    'success': False,
                    'error': 'No files provided'
                }), 400
            
            files = request.files.getlist('files')
            
            if not files or len(files) == 0:
                return jsonify({
                    'success': False,
                    'error': 'No files selected'
                }), 400
            
            results = []
            
            for file in files:
                if not file.filename or file.filename == '':
                    continue
                
                try:
                    # Validate and scan each file
                    filename = file.filename or 'unknown'
                    temp_path = os.path.join(app.config['TEMP_UPLOAD_FOLDER'], 
                                            f"{uuid.uuid4()}_{secure_filename(filename)}")
                    file.save(temp_path)
                    
                    is_valid, error_msg = validator.validate_file(temp_path, filename)
                    if not is_valid:
                        os.remove(temp_path)
                        results.append({
                            'file_name': filename,
                            'success': False,
                            'error': error_msg
                        })
                        continue
                    
                    is_mime_valid, mime_type = scanner.validate_mime_type(temp_path)
                    if not is_mime_valid:
                        os.remove(temp_path)
                        results.append({
                            'file_name': filename,
                            'success': False,
                            'error': f'Invalid MIME type: {mime_type}'
                        })
                        continue
                    
                    ext = os.path.splitext(filename)[1].lower().lstrip('.')
                    result = scanner.scan_document(temp_path, ext)
                    
                    result['mime_type'] = mime_type
                    result['file_size'] = os.path.getsize(temp_path)
                    result['uploaded_at'] = time.time()
                    
                    if result['is_clean']:
                        permanent_path = os.path.join(app.config['UPLOAD_FOLDER'], 
                                                    f"{uuid.uuid4()}_{secure_filename(filename)}")
                        os.rename(temp_path, permanent_path)
                        result['storage_id'] = os.path.basename(permanent_path)
                    else:
                        os.remove(temp_path)
                    
                    results.append({
                        'file_name': filename,
                        'success': True,
                        'result': result
                    })
                
                except Exception as e:
                    results.append({
                        'file_name': filename,
                        'success': False,
                        'error': f'Error scanning file: {str(e)}'
                    })
            
            return jsonify({
                'success': True,
                'results': results,
                'total_files': len(files),
                'successful_scans': sum(1 for r in results if r.get('success', False))
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Server error: {str(e)}'
            }), 500
    
    @app.route('/api/info', methods=['GET'])
    def get_info():
        """Get scanner information"""
        return jsonify({
            'name': 'Meta Scanner',
            'version': '1.0.0',
            'description': 'Professional Document Security Scanner',
            'supported_formats': ['PDF', 'DOCX'],
            'max_file_size': app.config['MAX_FILE_SIZE'] / (1024 * 1024),
            'features': [
                'MIME Type Validation',
                'JavaScript Detection',
                'Macro Detection',
                'Embedded Object Detection',
                'External Link Analysis',
                'Metadata Scanning'
            ]
        }), 200
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        """Handle file too large error"""
        return jsonify({
            'success': False,
            'error': f'File too large. Maximum size is {app.config["MAX_FILE_SIZE"] / (1024*1024):.0f}MB'
        }), 413
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'error': 'Endpoint not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500
    
    return app


if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5000)
