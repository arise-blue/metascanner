# Meta Scanner - User Guide

## Getting Started

### What is Meta Scanner?

Meta Scanner is a professional document security analysis tool that scans PDF and DOCX files for potential security threats. It helps you identify malicious content before opening untrusted documents.

### Why Use Meta Scanner?

- **Security**: Detect malicious macros, JavaScript, and embedded objects
- **Safety**: Know if a document is safe before opening it
- **Professional**: Enterprise-grade analysis with detailed reports
- **Private**: Your files are scanned server-side and deleted after analysis

## Using Meta Scanner

### Basic Scanning

1. **Open Meta Scanner** in your web browser
   - Navigate to the application URL
   - You'll see the main scan interface

2. **Upload a Document**
   - **Drag & Drop**: Drag PDF or DOCX files onto the upload area
   - **Click to Browse**: Click the upload area to select files from your computer
   - **Batch Upload**: Upload multiple files at once

3. **Wait for Scan**
   - The scanner analyzes your document
   - A progress indicator shows scanning status
   - Scanning typically takes 5-30 seconds per document

4. **Review Results**
   - **Verdict Badge**: Shows CLEAN, RISKY, or DANGEROUS
   - **Risk Level**: LOW, MEDIUM, or HIGH risk assessment
   - **Issues List**: Specific security problems found
   - **Recommendations**: Safe use guidance

### Understanding Results

#### Verdict Meanings

**CLEAN (Green Badge)**
- No security issues detected
- File is safe to use
- Risk Level: LOW
- Action: Safe to download and open

**RISKY (Yellow Badge)**
- 1 potential security issue found
- Exercise caution when using
- Risk Level: MEDIUM
- Action: Review issues carefully before opening

**DANGEROUS (Red Badge)**
- Multiple or critical issues found
- Strong recommendation against use
- Risk Level: HIGH
- Action: Do NOT open or execute this file

#### Issue Types

**JavaScript Detected**
- PDF contains executable JavaScript code
- Could run malicious scripts when opened
- Recommendation: Do not open from untrusted sources

**Macros Detected**
- DOCX contains VBA macros
- Could contain malicious code
- Recommendation: Disable macros or avoid if untrusted

**Embedded Objects**
- File contains embedded objects (images, files, data)
- Could be used to hide malicious content
- Recommendation: Verify source before opening

**Suspicious External Links**
- File contains links to external websites
- Could be phishing or malware distribution
- Recommendation: Don't click unknown links

**Malicious Keywords**
- File contains keywords associated with macro attacks
- Examples: CreateObject, Shell.Application, AutoOpen
- Recommendation: Avoid opening this file

**Active Content**
- PDF has auto-execution settings
- Could run code automatically when opened
- Recommendation: Do not open from untrusted sources

### Advanced Features

#### Batch Scanning
- Upload multiple documents at once
- See summary statistics for all files
- Quickly identify risky documents in a batch

#### Detailed Analysis
- Click to expand result details
- View specific security findings
- Check file metadata
- See external links detected
- Review macro keywords found

#### File Information
- File name and type
- File size
- MIME type
- Upload timestamp

## Safety Recommendations

### General Best Practices

1. **Verify Sources**
   - Only open documents from trusted sources
   - Be suspicious of unexpected attachments
   - Verify sender identity before opening

2. **Before Opening Documents**
   - Use Meta Scanner to scan untrusted documents
   - Review security verdict carefully
   - Check specific issues reported

3. **If Scan Shows Issues**
   - Don't open from unknown sources
   - Contact sender to verify document is legitimate
   - If critical issues, quarantine the file
   - Report to security team if at work

4. **Document Handling**
   - Keep antivirus software updated
   - Use modern, updated applications
   - Disable macros unless necessary
   - Block external content by default

### Red Flags

🚩 **Be Extra Careful With:**
- Documents from unknown senders
- Unsolicited email attachments
- Files with unusual extensions (.docm, .xlsm)
- Documents that ask to "enable macros"
- Files with multiple security issues

✅ **Generally Safe:**
- Documents from known contacts
- Official documents from organizations
- Files with CLEAN verdict
- Documents without macros/scripts
- Files from reputable sources

## FAQ

**Q: How long does scanning take?**
A: Most documents scan in 5-30 seconds. Larger files may take longer.

**Q: Where are my files stored?**
A: Files are not stored. Temporary files are deleted immediately after scanning.

**Q: Can Meta Scanner guarantee 100% safety?**
A: No security tool is 100% effective. Meta Scanner detects known threat patterns but sophisticated threats may evade detection.

**Q: What file types are supported?**
A: Currently supports PDF and DOCX files. Maximum file size is 50MB.

**Q: Can I scan a file multiple times?**
A: Yes, you can upload and scan the same file multiple times.

**Q: What does "RISKY" verdict mean?**
A: It means 1 potential security issue was found. Exercise caution and verify the source.

**Q: What if a legitimate file shows issues?**
A: Some legitimate files use macros or scripts. Verify with the file creator. Consider context and source.

**Q: Can I disable macros in Office?**
A: Yes. In Microsoft Office, go to File > Options > Trust Center > Trust Center Settings > Macro Settings.

**Q: Is my data private?**
A: Files are scanned server-side and not stored. However, for sensitive documents, you may want to scan locally or in a private environment.

## Troubleshooting

### File Won't Upload

**Issue**: Upload button doesn't work or file is rejected

**Solutions**:
- Check file format (must be PDF or DOCX)
- Verify file size (max 50MB)
- Try different browser or clear cache
- Ensure file isn't corrupted

### Scan Doesn't Complete

**Issue**: Scanning stops or appears stuck

**Solutions**:
- Wait longer (some files take 30+ seconds)
- Refresh page and try again
- Check file isn't corrupted
- Try with smaller file first

### Can't See Results

**Issue**: Results don't display after scanning

**Solutions**:
- Scroll down to see results
- Click on file result to expand details
- Check browser console for errors (F12)
- Try refreshing page

### Connection Errors

**Issue**: "Cannot connect to server" or API errors

**Solutions**:
- Ensure backend server is running
- Check internet connection
- Try different browser
- Clear browser cache

## Tips & Tricks

### Quick Scanning Workflow
1. Drag file to upload area
2. While scanning, read the features list
3. Click expanded results to see details
4. Reference recommendation for safety decision

### Batch Processing
- Upload multiple files together
- Review summary statistics first
- Focus on RISKY or DANGEROUS files
- Determine action per file

### Educational Use
- Use to learn about document threats
- Test with known malicious samples (carefully)
- Understand macro and JavaScript risks
- Improve document security awareness

## Support & Feedback

### Getting Help
- Check FAQ section above
- Review detailed analysis in results
- See SETUP guide for configuration
- Check GitHub Issues for known problems

### Report Issues
- Found a false positive?
- Discovered a missed threat?
- Want a new feature?
- Report on GitHub Issues

### Provide Feedback
- How can we improve?
- What features would help?
- Any suggestions?
- Contact us through GitHub

## Additional Resources

- **SETUP Guide**: [SETUP.md](../SETUP.md) - Installation and configuration
- **Architecture**: [ARCHITECTURE.md](../ARCHITECTURE.md) - Technical details
- **README**: [README.md](../README.md) - Project overview
- **GitHub**: [meta-scanner](https://github.com/yourusername/meta-scanner)

---

**Last Updated**: May 2024  
**Version**: 1.0.0

**Stay Safe Online! 🔒**
