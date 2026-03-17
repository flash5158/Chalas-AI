import os
import sys
import re
from pypdf import PdfReader
from docx import Document

class DocumentReader:
    def read_file(self, filepath):
        if not os.path.exists(filepath):
            return f"Error: File not found at {filepath}"
        
        ext = os.path.splitext(filepath)[1].lower()
        
        try:
            raw_text = ""
            if ext == ".pdf":
                raw_text = self._read_pdf(filepath)
            elif ext == ".docx":
                raw_text = self._read_docx(filepath)
            elif ext in [".txt", ".md", ".py", ".sh", ".json", ".csv", ".js", ".css", ".html"]:
                raw_text = self._read_text(filepath)
            else:
                return f"Error: Unsupported file type {ext}"
            
            # Clean and Normalize
            return self._clean_text(raw_text)
            
        except Exception as e:
            return f"Error reading file: {e}"

    def _read_pdf(self, filepath):
        """Robust PDF extraction with whitespace preservation."""
        try:
            reader = PdfReader(filepath)
            text = []
            for i, page in enumerate(reader.pages):
                if i > 50: # Safety cap for massive books
                    text.append("\n[...Truncated: PDF too large for direct context...]")
                    break
                
                # layout=True helps preserve whitespace in some cases, 
                # but standard extract_text() usually needs help with newlines
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
            
            full_text = "\n\n".join(text)
            
            # Context Window Safety Net
            if len(full_text) > 30000:
                return full_text[:30000] + "\n\n[WARNING: Document truncated to 30k chars to prevent crash. Use RAG for full access.]"
            return full_text
        except Exception as e:
            return f"[PDF Error: {e}]"

    def _read_docx(self, filepath):
        """Robust DOCX extraction."""
        try:
            doc = Document(filepath)
            text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text.append(para.text)
            return "\n\n".join(text)
        except Exception as e:
            return f"[DOCX Error: {e}]"

    def _read_text(self, filepath):
        """Reads plain text with fallback encodings."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        except Exception as e:
            # Fallback for weird encodings
            with open(filepath, 'r', encoding='latin-1', errors='replace') as f:
                return f.read()

    def _clean_text(self, text):
        """
        Sanitizes text to fix 'mashed' words and normalize whitespace.
        - Fixes: 'Elpaístambiénharedu...' -> 'El país también ha redu...' (Best effort via heuristics if pdf is broken)
        - Normalizes multiple spaces/newlines
        - Trims garbage
        """
        if not text: return ""

        # 1. Normalize line breaks (Windows/Unix)
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # 2. Fix common PDF extraction artifact: hyphenated words across lines
        # e.g., "infor-\nmation" -> "information"
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
        
        # 3. Fix simple "mashed" text where lowerCase meets UpperCase without space (camelCase style error in extraction)
        # e.g., "end.The" -> "end. The"
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        
        # 4. Fix period without space: "end.start" -> "end. start" (careful with URLs/numbers)
        # Look for: [letter][.][letter] -> [letter]. [letter]
        text = re.sub(r'([a-z]{2,})\.([A-Z])', r'\1. \2', text)
        
        # 5. Collapse multiple spaces into one
        text = re.sub(r'[ \t]+', ' ', text)
        
        # 6. Collapse multiple newlines (max 2) to preserve paragraphs but remove huge gaps
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        return text.strip()
