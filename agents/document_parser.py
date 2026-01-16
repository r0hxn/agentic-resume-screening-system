"""
Document Parser Agent
Responsibility: Parse resume files (PDF/DOCX) and extract raw text content.
"""
import os
from typing import Any, Dict
import fitz  # PyMuPDF
from docx import Document


class DocumentParserAgent:
    """
    Agent responsible for parsing resume documents.
    Supports PDF and DOCX formats.
    """
    
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.doc'}
    
    def __init__(self):
        self.name = "DocumentParserAgent"
    
    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse the resume file and extract text content.
        
        Args:
            state: Current screening state with resume_path
            
        Returns:
            Updated state with resume_text and file_type
        """
        print(f"\n{'='*50}")
        print(f"[SEARCH] {self.name}: Starting document parsing...")
        print(f"{'='*50}")
        
        resume_path = state.get("resume_path", "")
        errors = state.get("errors", []).copy()
        
        # Validate file exists
        if not os.path.exists(resume_path):
            error_msg = f"Resume file not found: {resume_path}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "resume_text": None,
                "file_type": None,
                "errors": errors,
                "current_agent": self.name
            }
        
        # Get file extension
        _, ext = os.path.splitext(resume_path)
        ext = ext.lower()
        
        if ext not in self.SUPPORTED_EXTENSIONS:
            error_msg = f"Unsupported file format: {ext}. Supported: {self.SUPPORTED_EXTENSIONS}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "resume_text": None,
                "file_type": ext,
                "errors": errors,
                "current_agent": self.name
            }
        
        # Parse based on file type
        try:
            if ext == '.pdf':
                resume_text = self._parse_pdf(resume_path)
            elif ext in {'.docx', '.doc'}:
                resume_text = self._parse_docx(resume_path)
            else:
                resume_text = None
                
            if not resume_text or len(resume_text.strip()) == 0:
                error_msg = "Could not extract any text from the resume"
                print(f"[WARN] {error_msg}")
                errors.append(error_msg)
            else:
                print(f"[OK] Successfully extracted {len(resume_text)} characters from {ext} file")
                print(f"[DOC] Preview (first 200 chars): {resume_text[:200]}...")
                
            return {
                **state,
                "resume_text": resume_text,
                "file_type": ext,
                "errors": errors,
                "current_agent": self.name
            }
            
        except Exception as e:
            error_msg = f"Error parsing resume: {str(e)}"
            print(f"[ERROR] {error_msg}")
            errors.append(error_msg)
            return {
                **state,
                "resume_text": None,
                "file_type": ext,
                "errors": errors,
                "current_agent": self.name
            }
    
    def _parse_pdf(self, file_path: str) -> str:
        """Extract text from PDF file using PyMuPDF."""
        print(f"[READ] Parsing PDF: {file_path}")
        doc = fitz.open(file_path)
        text_parts = []
        
        for page_num, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                text_parts.append(text)
            print(f"   Page {page_num + 1}: {len(text)} characters extracted")
        
        doc.close()
        return "\n".join(text_parts)
    
    def _parse_docx(self, file_path: str) -> str:
        """Extract text from DOCX file using python-docx."""
        print(f"[READ] Parsing DOCX: {file_path}")
        doc = Document(file_path)
        text_parts = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)
        
        print(f"   Extracted {len(text_parts)} text blocks")
        return "\n".join(text_parts)
