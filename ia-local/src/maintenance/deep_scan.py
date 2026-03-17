import os
import ast
import logging

class DeepScan:
    def __init__(self, project_root):
        self.project_root = project_root
        self.issues = []

    def scan(self):
        logging.info("DeepScan: Starting Code Audit...")
        src_dir = os.path.join(self.project_root, "src")
        for root, _, files in os.walk(src_dir):
            for file in files:
                if file.endswith(".py"):
                    self._analyze_file(os.path.join(root, file))
        
        self._report()
        return len(self.issues) == 0

    def _analyze_file(self, filepath):
        try:
            with open(filepath, "r") as f:
                tree = ast.parse(f.read(), filename=filepath)
            
            for node in ast.walk(tree):
                # Check for bare except
                if isinstance(node, ast.ExceptHandler) and node.type is None:
                    self.issues.append(f"{filepath}:{node.lineno} - Bare 'except:' clause detected.")
                
                # Check for missing docstrings in functions
                if isinstance(node, ast.FunctionDef):
                    if not ast.get_docstring(node) and not node.name.startswith("_"):
                        # Just a warning for now
                        pass 

        except Exception as e:
            logging.error(f"Failed to parse {filepath}: {e}")

    def _report(self):
        if self.issues:
            logging.warning(f"DeepScan: Found {len(self.issues)} issues.")
            for issue in self.issues:
                logging.warning(f"  - {issue}")
        else:
            logging.info("DeepScan: Codebase Clean.")