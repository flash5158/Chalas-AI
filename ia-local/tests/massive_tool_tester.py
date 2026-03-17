import os
import sys

# [SYSTEM STABILITY] fix OpenMP crash
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import json
import unittest
from termcolor import colored

# Add src to python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src_path = os.path.join(project_root, "src")
sys.path.append(src_path)

from core.engine import ChalasEngine
from core.tool_router import ToolRouter

class MassiveToolTester(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        print(colored("=== INITIATING MASSIVE TESTING SUITE ===", "yellow", attrs=["bold"]))
        cls.engine = ChalasEngine()
        cls.router = ToolRouter(cls.engine)
        cls.output_dir = "data/outputs"
        if not os.path.exists(cls.output_dir):
            os.makedirs(cls.output_dir)

    def test_generate_document_pdf(self):
        print(colored("\n[TEST] generate_document (PDF)...", "cyan"))
        content = "Test content for PDF generation."
        result = self.router._tool_generate_document(content, format="pdf")
        print(f"Result: {result}")
        self.assertIn("PDF Created", result)
        self.assertIn(".pdf", result)
        
        # Verify file exists
        filepath = os.path.join(self.output_dir, "document.pdf")
        self.assertTrue(os.path.exists(filepath), f"File {filepath} was not created.")
        print(colored("  - PDF Creation: OK", "green"))

    def test_generate_document_docx(self):
        print(colored("\n[TEST] generate_document (DOCX)...", "cyan"))
        content = "Test content for DOCX generation."
        result = self.router._tool_generate_document(content, format="docx")
        print(f"Result: {result}")
        self.assertIn("DOCX Created", result)
        self.assertIn(".docx", result)
        
        # Verify file exists
        filepath = os.path.join(self.output_dir, "document.docx")
        self.assertTrue(os.path.exists(filepath), f"File {filepath} was not created.")
        print(colored("  - DOCX Creation: OK", "green"))

    def test_list_system_dir(self):
        print(colored("\n[TEST] list_system_dir...", "cyan"))
        result = self.router._tool_list_system_dir(path=".")
        print(f"Result (truncated): {result[:100]}...")
        self.assertIsInstance(result, str)
        self.assertNotIn("Error", result)
        print(colored("  - Directory Listing: OK", "green"))

    def test_non_existent_tool(self):
        print(colored("\n[TEST] non_existent_tool (Hallucination Check)...", "cyan"))
        ai_output = "<tool_call>{'name': 'non_existent', 'args': {}}</tool_call>"
        results = self.router.handle_tool_calls(ai_output)
        print(f"Result: {results}")
        self.assertEqual(len(results), 1)
        self.assertIn("Error: Herramienta 'non_existent' no existe.", results[0]["result"])
        print(colored("  - Error Handling (Missing Tool): OK", "green"))

    def test_malformed_json_extraction(self):
        print(colored("\n[TEST] malformed_json_extraction (Enforcement Check)...", "cyan"))
        # Test: <tool_call>Non-JSON content</tool_call> -> Should report parser error
        ai_output = "<tool_call>generate_document {'content': 'test', 'format': 'pdf'}</tool_call>"
        results = self.router.handle_tool_calls(ai_output)
        print(f"Result: {results}")
        self.assertEqual(len(results), 1)
        self.assertIn("Error: El comando dentro de <tool_call> debe ser un JSON válido", results[0]["result"])
        print(colored("  - JSON Enforcement: OK", "green"))

if __name__ == "__main__":
    unittest.main()
