import traceback
import sys
import glob
import os
import json
import time
import random
from termcolor import colored
from mlx_lm import generate
from.evolution import EvolutionManager

class AutonomyManager:
    def __init__(self, engine):
        self.engine = engine
        self.evolver = EvolutionManager(engine)

    def heal(self, exception):
        print(colored("\n[AUTONOMY] SYSTEM CRASH DETECTED!", "red", attrs=['bold', 'blink']))
        print(colored(f"[AUTONOMY] Error: {exception}", "red"))
        
        # 1. Capture Traceback
        tb = traceback.format_exc()
        print(colored("[AUTONOMY] Analyzing traceback...", "yellow"))

        # 2. Identify the culprit file
        culprit_file = self._find_culprit_file(tb)
        if not culprit_file:
            print(colored("[AUTONOMY] Could not identify source file to fix. Aborting repair.", "red"))
            return False

        print(colored(f"[AUTONOMY] Culprit identified: {culprit_file}", "yellow"))
        
        # 3. Formulate Repair Instruction
        instruction = f"Fix the following Python crash in {culprit_file}:\nError: {exception}\nTraceback:\n{tb}\n\nMake sure the new code is valid and fixes the bug."
        
        # 4. Use Evolution Manager to apply fix
        original_target = self.evolver.target_file
        self.evolver.target_file = culprit_file
        
        result = self.evolver.attempt_evolution(instruction)
        
        # Restore target
        self.evolver.target_file = original_target
        
        if "SUCCESS" in result:
             print(colored("[AUTONOMY] REPAIR SUCCESSFUL. System patched.", "green"))
             return True
        else:
             print(colored(f"[AUTONOMY] REPAIR FAILED: {result}", "red"))
             return False

    def scan_system(self):
        print(colored("\n[AUTONOMY] Scanning system integrity...", "cyan"))
        files = glob.glob("src/**/*.py", recursive=True)
        issues_found = []
        
        for file in files:
            print(f"Scanning {file}...", end="\r")
            try:
                with open(file, 'r') as f:
                    compile(f.read(), file, 'exec')
            except SyntaxError as e:
                print(colored(f"\n[AUTONOMY] Syntax Error in {file}: {e}", "red"))
                issues_found.append(file)
        
        print(colored(f"\n[AUTONOMY] Scan complete. Issues found: {len(issues_found)}", "green" if len(issues_found) == 0 else "red"))
        return issues_found

    def auto_fix(self, issues):
        """Automatically triggers specialized repair protocols based on found issues."""
        if not issues:
            return
            
        print(colored(f"[AUTONOMY] Initiating Auto-Repair Protocol for {len(issues)} files...", "yellow"))
        
        # Trigger audit_fix.py logic
        import subprocess
        try:
            # We run it as a subprocess to maintain isolation
            subprocess.run([sys.executable, "src/maintenance/audit_fix.py"], check=True)
            print(colored("[AUTONOMY] Global Audit & Fix complete.", "green"))
        except Exception as e:
            print(colored(f"[AUTONOMY] Global repair failed: {e}", "red"))

    def _find_culprit_file(self, tb):
        lines = tb.split('\n')
        for line in reversed(lines):
            if 'File "' in line and 'src/' in line:
                parts = line.split('"')
                if len(parts) > 1:
                    full_path = parts[1]
                    if "src/" in full_path:
                        return full_path[full_path.find("src/"):]
        return "src/core/engine.py" # Default fallback

class AntigravityEngine:
    def __init__(self, engine):
        self.engine = engine
        self.knowledge_base = "data/knowledge_base"
        self.dream_data_path = "data/dream_data_v2.jsonl"
        self.adapter_path = "models/adapters"
        
        if not os.path.exists(self.knowledge_base):
            os.makedirs(self.knowledge_base)
        if not os.path.exists(self.adapter_path):
            os.makedirs(self.adapter_path)

    def scavenger(self):
        """Scans local knowledge base for raw text."""
        print(colored("[SCAVENGER] Hunting for knowledge...", "cyan"))
        found_files = []
        for root, dirs, files in os.walk(self.knowledge_base):
            for file in files:
                if file.endswith(('.txt', '.md', '.py')):
                    found_files.append(os.path.join(root, file))
        return found_files

    def synthesizer(self):
        """Generates synthetic Q&A data from found files."""
        files = self.scavenger()
        if not files:
            print(colored("[SYNTHESIZER] No files found to dream about.", "red"))
            return
        print(colored("[SYNTHESIZER] Dreaming about the following files:", "cyan"))
        for file in files:
            print(file)
        print(colored("[SYNTHESIZER] Done dreaming.", "green"))
        return