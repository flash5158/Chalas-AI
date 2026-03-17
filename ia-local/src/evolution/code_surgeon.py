import os
import shutil
import logging

class CodeSurgeon:
    def __init__(self, project_root):
        self.project_root = project_root
        self.sandbox_dir = os.path.join(project_root, "sandbox", "candidate_vNext")
        self.src_dir = os.path.join(project_root, "src")

    def prepare_candidate(self):
        """Clones the current src/ directory to the sandbox."""
        if os.path.exists(self.sandbox_dir):
            shutil.rmtree(self.sandbox_dir)
        
        logging.info(f"Cloning {self.src_dir} to {self.sandbox_dir}")
        shutil.copytree(self.src_dir, os.path.join(self.sandbox_dir, "src"))
        
        # Also copy requirements or other root files if needed
        # For now, just src/ is critical for logic

    def apply_patch(self, file_rel_path, new_content):
        """Applies a patch to a file in the sandbox.
        
        Args:
            file_rel_path: Path relative to project root (e.g. 'src/core/engine.py')
            new_content: The full new content of the file.
        """
        target_path = os.path.join(self.sandbox_dir, file_rel_path)
        
        # Security check: Ensure we are writing inside sandbox
        if not os.path.abspath(target_path).startswith(os.path.abspath(self.sandbox_dir)):
            raise ValueError(f"Security Violation: Attempted write outside sandbox: {target_path}")

        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        logging.info(f"Applying patch to {target_path}")
        with open(target_path, 'w') as f:
            f.write(new_content)
        
        return True