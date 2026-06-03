import os
from datetime import timedelta

class Config:
    """Base configuration"""
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    TEMP_UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'temp')
    
    # MIME types
    ALLOWED_MIMES = {
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    
    # Security settings
    DANGEROUS_KEYWORDS = [
        'eval',
        'exec',
        'setTimeout',
        'setInterval',
        'dangerouslySetInnerHTML',
        'innerHTML',
        '__import__',
        'subprocess',
        'os.system',
    ]
    
    MACRO_KEYWORDS = [
        'VBScript',
        'Macro',
        'AutoOpen',
        'AutoClose',
        'Document_Open',
        'Workbook_Open',
        'CreateObject',
        'GetObject',
        'Shell.Application',
        'WScript.Shell',
        'PowerShell',
        'cmd.exe',
        'certutil',
        'rundll32',
        'regsvr32',
        'wscript',
        'cscript',
        'mshta',
        'AppActivate',
        'SendKeys',
        'Environ',
        'SpecialFolders',
        'WinHTTPRequest',
        'MSXML2.XMLHttp',
        'InternetExplorer.Application',
        'CallByName',
        'Application.ActivateMicrosoftApp',
    ]

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'test_uploads')

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
