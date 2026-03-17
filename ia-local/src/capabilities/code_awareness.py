import os

class CodeAwareness:
    def __init__(self, root_dir="src"):
        self.root_dir = root_dir
        print(f"[CODE AWARENESS] Initialized on {root_dir}")
    
    def scan_codebase(self):
        """Returns a high-level summary of the codebase structure."""
        summary = "--- CODEBASE STRUCTURE ---\n"
        for root, dirs, files in os.walk(self.root_dir):
            level = root.replace(self.root_dir, '').count(os.sep)
            indent = '  ' * (level)
            summary += f"{indent}{os.path.basename(root)}/\n"
            sub_indent = '  ' * (level + 1)
            for f in files:
                if f.endswith(('.py', '.js', '.css', '.html')):
                    summary += f"{sub_indent}{f}\n"
        return summary

    def read_file(self, path):
        """Reads a file within the project."""
        try:
            # Security: Prevent reading files outside the project
            if ".." in path or path.startswith("/"):
                return "Security Error: Illegal path access."
            
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {e}"

    def write_file_patch(self, path, content):
        """Writes/Patches a file (Basic implementation)."""
        try:
            if ".." in path or path.startswith("/"):
                 return "Security Error: Illegal path access."
            
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Successfully wrote to {path}"
        except Exception as e:
            return f"Error writing file: {e}"

    def analyze_code(self, code):
        return "Code Analysis (Functionality not yet implemented)"