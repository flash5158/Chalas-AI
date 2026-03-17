import subprocess
import re
import os
import sys

class CodeRunner:
    def __init__(self, timeout=10):
        self.timeout = timeout

    def execute_python_block(self, code):
        print("⚡ Executing Code Sandbox...")
        try:
            # Security Note: This is a local sovereign AI, executed by owner. 
            # We assume basic trust but run in subprocess for stability.
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            return result.stdout if result.returncode == 0 else result.stderr
        except subprocess.TimeoutExpired:
            return "❌ Error: Code execution timed out."
        except Exception as e:
            return f"❌ Error: {str(e)}"

class OfflineScraper:
    def __init__(self, input_dir="input/"):
        self.input_dir = input_dir

    def extract_text(self):
        # Fallback regex extraction if bs4 is missing
        print("🕷️ Scraping offline HTMLs...")
        results = {}
        if not os.path.exists(self.input_dir): return results

        for f in os.listdir(self.input_dir):
            if f.endswith(".html") or f.endswith(".htm"):
                path = os.path.join(self.input_dir, f)
                with open(path, 'r', encoding='utf-8') as html_file:
                    content = html_file.read()
                    # Remove script/style first
                    content = re.sub(r'<(script|style).*?</\1>', '', content, flags=re.DOTALL)
                    # Remove tags
                    text = re.sub(r'<[^>]+>', '\n', content)
                    # Clean whitespace
                    clean_text = re.sub(r'\n+', '\n', text).strip()
                    results[f] = clean_text
        return results