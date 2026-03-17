import os
import tempfile

import reportlab.lib.pagesizes as pagesizes
from reportlab.pdfgen import canvas
import reportlab.lib.utils as rl_utils
import docx
import itertools

class DocumentGenerator:
    def __init__(self, output_dir="data/outputs"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def generate_pdf(self, content, filename="document.pdf"):
        filepath = os.path.join(self.output_dir, filename)
        try:
            c = canvas.Canvas(filepath, pagesize=pagesizes.letter)
            width, height = pagesizes.letter
            
            # Simple text wrapping logic
            text_object = c.beginText(40, height - 40)
            text_object.setFont("Helvetica", 12)
            
            max_width = width - 80
            
            lines = content.split('\n')
            for line in lines:
                # Basic wrapping check (very simple)
                if len(line) * 7 > max_width: # Approx char width
                    # Split line (naive)
                    chunks = [line[i:i+80] for i in range(0, len(line), 80)]
                    for chunk in chunks:
                        text_object.textLine(chunk)
                else:
                    text_object.textLine(line)
            
            c.drawText(text_object)
            c.save()
            return f"SUCCESS: PDF saved to {filepath}"
        except Exception as e:
            return f"ERROR generating PDF: {e}"

    def generate_docx(self, content, filename="document.docx"):
        filepath = os.path.join(self.output_dir, filename)
        try:
            doc = docx.Document()
            doc.add_heading('Generated Document', 0)
            
            for paragraph in content.split('\n'):
                if paragraph.strip():
                    doc.add_paragraph(paragraph)
            
            doc.save(filepath)
            return f"SUCCESS: DOCX saved to {filepath}"
        except Exception as e:
            return f"ERROR generating DOCX: {e}"

    def generate_markdown(self, content, filename="document.md"):
        filepath = os.path.join(self.output_dir, filename)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return f"SUCCESS: Markdown saved to {filepath}"
        except Exception as e:
            return f"ERROR generating Markdown: {e}"
